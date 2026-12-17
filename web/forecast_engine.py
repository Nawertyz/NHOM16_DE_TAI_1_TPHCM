"""Run the original D4.8 notebook functions without Colab or notebook side effects."""
import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache, wraps
from collections import OrderedDict
from hashlib import sha256
from threading import RLock

import numpy as np

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODELS = ('OLS', 'Ridge', 'Lasso', 'Elastic Net', 'Persistence', 'Climatology')

# Only import definitions and constants; do not execute research experiments or key prompts.
CELLS = {
    10: (218, None), 11: (75, None), 12: (184, None),
    16: (593, None), 29: (371, None), 50: (201, None),
    63: (56, None), 77: (145, {'_d4_prepare_latest_inputs', '_d4_reselect_lambdas_by_past_only'}),
    81: (None, {'up_merge', 'up_refresh', 'up_daily', 'up_features', 'up_fit', 'up_path', 'up_forecast', 'up_weather_display', 'up_today'}),
    82: (None, {'vn_chon_nguon'}),
}

@lru_cache(maxsize=1)
def definitions():
    book = json.loads((ROOT / 'notebooks/Phan_D.ipynb').read_text(encoding='utf-8'))
    compiled = []
    for i, (stop, names) in CELLS.items():
        source = ''.join(book['cells'][i]['source'])
        # Keep the research file intact. Avoid eagerly evaluating 1/0 in the SVD fallback.
        if i == 10:
            source = source.replace(
                's_inv = np.where(s > cutoff, 1.0 / s, 0.0)',
                's_inv = np.divide(1.0, s, out=np.zeros_like(s, dtype=float), where=s > cutoff)',
            )
        selected = []
        for node in ast.parse(source).body:
            if stop and node.lineno >= stop:
                continue
            if isinstance(node, ast.ImportFrom):
                # Notebook display helpers are never called by the web forecast.
                if (node.module or '').split('.')[0] not in {'IPython', 'matplotlib'}:
                    selected.append(node)
            elif isinstance(node, ast.Import):
                node.names = [name for name in node.names if name.name.split('.')[0] not in {'IPython', 'matplotlib'}]
                if node.names:
                    selected.append(node)
            elif isinstance(node, (ast.FunctionDef, ast.ClassDef)) and (names is None or node.name in names):
                selected.append(node)
            elif names is None and isinstance(node, (ast.Assign, ast.AnnAssign)):
                selected.append(node)
        compiled.append(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), f'Phan_D.ipynb:cell-{i}', 'exec'))
    return compiled


def read_table(path):
    table = pd.read_csv(ROOT / path)
    table.columns = [c.split(' – ')[0] for c in table.columns]
    return table


def prepare_data():
    raw = read_table('data/snapshots/D4_08/PM25_HOURLY.csv')
    weather = read_table('data/snapshots/D4_08/ERA5_HOURLY.csv')
    fire = read_table('data/features/D3/D3_03_FIRMS_DAC_TRUNG_NGAY.csv')
    stations = read_table('data/stations/DANH_SACH_2_TRAM_SU_DUNG.csv')
    cols = list(read_table('data/features/D3/D3_01_DAC_TRUNG_DU_BAO.csv').columns)
    features = [f'pm25_lag{k}' for k in (0,1,2,3,7,14)] + ['pm25_roll_mean_7','pm25_roll_mean_14','day_of_week','is_weekend','month','day_of_year','is_dry_season','is_tet','is_pre_tet','is_post_tet','fourier_sin1','fourier_cos1','fourier_sin2','fourier_cos2','temp_mean','rh_mean','precip_sum','pressure_mean','wind_speed_mean','wind_u_mean','wind_v_mean'] + [c for c in cols if c.startswith(('fire_','frp_','straw_','station_327'))]
    if len(features) != 37:
        raise ValueError(f'Expected 37 original features, got {len(features)}')
    for table in (raw, weather):
        table['datetime_utc'] = pd.to_datetime(table['datetime_utc'], utc=True, format='mixed')
    return raw, weather, fire, stations, features


def _input_key(value):
    # Hash every row, including order and index. A refreshed hour may correct
    # earlier observations even when the latest timestamp is unchanged.
    if isinstance(value, pd.DataFrame):
        hashes = pd.util.hash_pandas_object(value, index=True)
        return (tuple(value.columns), tuple(value.dtypes), sha256(hashes.values).digest())
    if isinstance(value, np.ndarray):
        return (value.shape, value.strides, value.dtype.str, sha256(value.tobytes()).digest())
    if isinstance(value, list):
        return tuple(value)
    return value


class _Memo:
    """Bounded per-process reuse for pure notebook operations only."""
    def __init__(self, limit):
        self.limit = limit
        self.entries = OrderedDict()
        self.lock = RLock()

    def wrap(self, fn):
        @wraps(fn)
        def call(*args, **kwargs):
            key = (tuple(map(_input_key, args)),
                   tuple((k, _input_key(v)) for k, v in sorted(kwargs.items())))
            with self.lock:
                if key not in self.entries:
                    self.entries[key] = fn(*args, **kwargs)
                    if len(self.entries) > self.limit:
                        self.entries.popitem(last=False)
                self.entries.move_to_end(key)
                result = self.entries[key]
            # Fitted arrays are read-only inputs to later calculations.
            return result.copy() if isinstance(result, pd.DataFrame) else result
        return call


_daily = _Memo(16)
_svd = _Memo(16)
_paths = _Memo(512)


def namespace(data, work):
    import threading
    raw, weather, fire, stations, features = data
    ns = {'__name__': 'notebook_d48', 'UP_DIR': Path(work), 'UP_LOCK': threading.RLock(), 'UP_MODELS': MODELS,
          'UP_WEATHER': ['temp_mean','rh_mean','precip_sum','pressure_mean','wind_speed_mean','wind_u_mean','wind_v_mean'],
          'up_raw': raw, 'up_weather': weather, 'df_fire_daily': fire, 'df_stations': stations,
          'feat_cols': features, 'DRY_SEASON_MONTHS': (12,1,2,3,4)}
    for code in definitions():
        exec(code, ns)
    # Live API frames may contain Timestamp objects while CSV snapshots contain strings.
    # Normalize both before concatenating; pandas 2.x otherwise infers one format.
    def merge_hourly(old, new, keys):
        frames = []
        for table in (old, new):
            if not table.empty:
                table = table.copy()
                table['datetime_utc'] = pd.to_datetime(table['datetime_utc'], utc=True, format='mixed')
                frames.append(table)
        if not frames:
            return old.copy()
        return pd.concat(frames, ignore_index=True).drop_duplicates(keys, keep='last').sort_values('datetime_utc').reset_index(drop=True)
    ns['up_merge'] = merge_hourly
    # Each namespace owns its classes. Keep the original solver, grids,
    # stopping criteria, and chronological validation folds.
    ns['up_daily'] = _daily.wrap(ns['up_daily'])
    ns['svd_mot_phia_jacobi'] = _svd.wrap(ns['svd_mot_phia_jacobi'])
    cd = ns['ElasticNetCD']
    cd.compute_path = staticmethod(_paths.wrap(cd.compute_path))
    return ns


def forecast(day, threshold=12, gap=4, refresh=False, api_key=None, data=None, include_weather=True):
    if not 1 <= threshold <= 24 or not 1 <= gap <= 7:
        raise ValueError('Ngưỡng 1–24 giờ, giới hạn thiếu 1–7 ngày.')
    day = pd.Timestamp(day).normalize()
    with TemporaryDirectory(prefix='pm25-') as work:
        ns = namespace(data if data is not None else prepare_data(), work)
        status = None
        if refresh:
            if not api_key:
                raise ValueError('Chưa cấu hình OPENAQ_API_KEY trên máy chủ.')
            ns['aq_client'] = ns['OpenAQClient'](api_key=api_key, cache_dir=str(Path(work)/'aq'))
            ns['meteo_client'] = ns['OpenMeteoClient'](cache_dir=str(Path(work)/'meteo'))
            status = ns['up_refresh']()
        errors = []
        for station in ns['vn_chon_nguon'](day, threshold, gap):
            try:
                result = ns['up_forecast'](station, day, threshold, gap, False)
                break
            except (ValueError, RuntimeError) as exc:
                errors.append(f'{station}: {exc}')
        else:
            raise ValueError('Không thể dự báo: ' + '; '.join(errors))
        target = day + pd.Timedelta(days=1)
        if set(result.model) != set(MODELS) or not pd.to_datetime(result.requested_t).eq(day).all():
            raise RuntimeError('Kết quả thiếu mô hình hoặc sai ngày đầu vào.')
        for _, rows in result.groupby('model'):
            dates = pd.DatetimeIndex(rows.sort_values('step').date)
            if dates.max() != target or not dates.equals(pd.date_range(dates.min(), target)):
                raise RuntimeError('Chuỗi dự báo không tới đúng ngày đích.')
        weather = []
        if include_weather:
            for offset, label in ((-7,'Ngày t−7'),(0,'Ngày t'),(1,'Ngày t+1')):
                item = ns['up_weather_display'](station, day + pd.Timedelta(days=offset))
                weather.append(dict(item, Vai_tro=label))
        return result, weather, status

def refresh_data(data, api_key):
    """Return a refreshed snapshot; the web caches it for an hour."""
    if not api_key:
        raise ValueError('Chưa cấu hình OPENAQ_API_KEY trên máy chủ.')
    with TemporaryDirectory(prefix='pm25-refresh-') as work:
        ns = namespace(data, work)
        ns['aq_client'] = ns['OpenAQClient'](api_key=api_key, cache_dir=str(Path(work)/'aq'))
        ns['meteo_client'] = ns['OpenMeteoClient'](cache_dir=str(Path(work)/'meteo'))
        status = ns['up_refresh']()
        # Only return status fields needed for display; never expose request details.
        status = {'results': [
            {'kind': x.get('kind'), 'records': x.get('records', 0),
             'error': bool(x.get('error')), 'incomplete': bool((x.get('provenance') or {}).get('incomplete_chunks') or (x.get('provenance') or {}).get('failed_chunks'))}
            for x in status.get('results', [])]}
        return (ns['up_raw'], ns['up_weather'], *data[2:]), status


class ForecastBatch:
    """One immutable data vintage shared by sessions, with bounded date results."""
    def __init__(self, base, key, today, threshold, gap):
        from concurrent.futures import Future
        from threading import Thread
        from uuid import uuid4
        self.version = uuid4().hex
        self.source = Future()
        self._locks = [RLock() for _ in range(8)]

        @lru_cache(maxsize=64)
        def calculate(target):
            data, _ = self.source.result()
            expected = pd.Timestamp(target)
            output = forecast(expected - pd.Timedelta(days=1), threshold, gap, data=data)
            # Reject invalid output before lru_cache stores it for subsequent retries.
            rows = output[0]
            if rows.empty or not rows.groupby('model').date.max().eq(expected).all():
                raise RuntimeError('Ngày kết quả không khớp.')
            return output

        self._calculate = calculate

        def warm():
            try:
                self.source.set_result(refresh_data(base, key))
            except Exception as exc:
                # Never retain a request, its headers, or a traceback in the cache.
                self.source.set_result((base, {'results': [
                    {'kind': 'PM2.5', 'error': True, 'reason': type(exc).__name__}]}))
                return
            for offset in (0, 1):
                try:
                    self.predict(today + pd.Timedelta(days=offset))
                except Exception:
                    # Failed calculations are not cached. A foreground request
                    # retries and reports the usual message to the visitor.
                    continue

        if key:
            Thread(target=warm, daemon=True, name='pm25-warm').start()
        else:
            self.source.set_result((base, None))

    def predict(self, target):
        # Serialize duplicate requests, including a visitor joining a warm-up.
        with self._locks[target.toordinal() % len(self._locks)]:
            return self._calculate(target)


def forecast_csv(path):
    """Export the displayed forecast and preserve absent observations as blanks."""
    columns = {
        'date': 'Ngày', 'source': 'Nguồn', 'pm25': 'PM2.5 dự báo',
        'aqi': 'AQI', 'level': 'Mức độ', 'actual': 'Thực đo',
        'abs_error': 'Sai số tuyệt đối', 'model': 'Mô hình',
    }
    return path[list(columns)].rename(columns=columns).to_csv(index=False).encode('utf-8-sig')
