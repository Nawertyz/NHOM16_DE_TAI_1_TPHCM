import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')

from datetime import date, timedelta
from html import escape
import logging
import math

import pandas as pd
import streamlit as st
from forecast_engine import forecast, prepare_data, refresh_data

THRESHOLD, GAP, DISPLAY_MODEL = 12, 4, 'Lasso'
PALETTE = {
    'Tốt': ('0–50', '#00e400', '#142b18', 'Có thể sinh hoạt ngoài trời bình thường.'),
    'Trung bình': ('51–100', '#ffff00', '#403900', 'Nhóm nhạy cảm nên giảm gắng sức kéo dài nếu cảm thấy khó chịu.'),
    'Kém': ('101–150', '#ff7e00', '#321800', 'Nhóm nhạy cảm giảm vận động kéo dài ngoài trời, ưu tiên nơi có không khí sạch.'),
    'Xấu': ('151–200', '#ff0000', '#ffffff', 'Mọi người giảm gắng sức ngoài trời; nhóm nhạy cảm hạn chế ra ngoài.'),
    'Rất xấu': ('201–300', '#8f3f97', '#ffffff', 'Hạn chế ra ngoài, ưu tiên không gian trong nhà có không khí sạch.'),
    'Nguy hại': ('301–500', '#7e0023', '#ffffff', 'Tránh hoạt động thể lực ngoài trời. Nếu đau ngực hoặc khó thở nghiêm trọng, tìm trợ giúp y tế khẩn cấp.'),
}

st.set_page_config(page_title='Dự báo PM2.5 | TP. Hồ Chí Minh', page_icon='🌿', layout='centered')
st.markdown("""
<style>
.stApp {background:#f1f5f7;color:#18333e}
[data-testid="stMainBlockContainer"] {max-width:860px;padding:4.5rem 1.1rem 3rem}
[data-testid="stVerticalBlockBorderWrapper"] {background:white;border-radius:20px;border-color:#dce5e8;box-shadow:0 4px 18px #18333e08}
[data-testid="stHeader"] {background:#f1f5f7e8}
[data-testid="stDateInput"] input {font-size:17px;font-weight:600}
[data-testid="stExpander"] {background:white;border-radius:14px}
h1,h2,h3 {color:#18333e!important;letter-spacing:-.025em}
.pm-head {padding:26px 24px 23px;border-radius:24px;color:white;background:linear-gradient(125deg,#103f48,#12665f);position:relative;overflow:hidden;margin-bottom:6px}
.pm-head:after {content:"";position:absolute;right:-48px;top:-80px;width:240px;height:240px;border:1px solid #ffffff29;border-radius:50%;box-shadow:0 0 0 26px #ffffff0b,0 0 0 52px #ffffff0b;pointer-events:none}
.pm-kicker {font-size:11px;letter-spacing:2px;font-weight:750;opacity:.8}
.pm-head h1 {color:white!important;font-size:clamp(30px,7vw,46px);line-height:1.08;margin:12px 0 9px;padding:0}
.pm-head p {margin:0;color:#e1f4ef;font-size:15px}
.pm-result {padding:24px;border-radius:18px;overflow:hidden;box-shadow:inset 0 0 0 1px #00000012}
.pm-label {font-size:13px;font-weight:650;opacity:.88}
.pm-number {font-size:clamp(44px,10vw,72px);font-weight:800;line-height:1.08;letter-spacing:-2px;margin:9px 0}
.pm-unit {font-size:17px;font-weight:600;letter-spacing:0}
.pm-level {display:inline-block;font-size:19px;font-weight:750;padding:5px 12px;border-radius:999px;background:#ffffff35}
.pm-note {color:#526872;font-size:13px;margin:9px 0 0;line-height:1.5}
.pm-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.pm-tile {background:#f1f5f7;border:1px solid #e4ebed;border-radius:13px;padding:13px;min-width:0}
.pm-tile span {display:block;color:#526872;font-size:12px;line-height:1.4}
.pm-tile b {display:block;color:#18333e;font-size:22px;line-height:1.25;margin-top:6px;overflow-wrap:anywhere}
.pm-legend {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.pm-swatch {border-radius:12px;padding:12px 10px;font-weight:700;line-height:1.5;font-size:14px}
.pm-swatch small {display:block;font-weight:600;font-size:12px}
.pm-path {border-left:6px solid var(--aq);border-radius:12px;background:#f1f5f7;padding:13px 15px;margin:8px 0;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;color:#18333e}
.pm-path strong {font-size:21px}
.pm-path small {display:block;color:#526872}
.pm-risk {border-left:6px solid var(--aq);border-radius:12px;background:#f1f5f7;color:#18333e;padding:14px;line-height:1.6}
@media(max-width:480px) {
[data-testid="stMainBlockContainer"] {padding:4.25rem .8rem 2.5rem}
.pm-head {padding:22px 18px}
.pm-result {padding:19px}
.pm-legend {grid-template-columns:repeat(2,minmax(0,1fr))}
.pm-tile {padding:10px}
.pm-tile b {font-size:18px}
}
</style>
<div class="pm-head">
<div class="pm-kicker">NHÓM 16 · CHẤT LƯỢNG KHÔNG KHÍ</div>
<h1>Dự báo PM2.5</h1>
<p>TP. Hồ Chí Minh · Trung bình ngày kế tiếp</p>
</div>
""", unsafe_allow_html=True)


def render(markup):
    st.markdown(markup, unsafe_allow_html=True)


def number(value, digits=2):
    try:
        v = float(value)
        if math.isfinite(v):
            return f'{v:.{digits}f}'.replace('.', ',')
    except (ValueError, TypeError):
        pass
    return 'Chưa có dữ liệu'


def tiles(items):
    render('<div class="pm-grid">' + ''.join(
        f'<div class="pm-tile"><span>{escape(str(label))}</span><b>{escape(str(value))}</b></div>'
        for label, value in items) + '</div>')


def result_card(title, pm25, aqi, level):
    _, bg, fg, _ = PALETTE.get(level, ('', '#e3ecee', '#18333e', ''))
    render(f'<div class="pm-result" style="background:{bg};color:{fg}">'
           f'<div class="pm-label">{escape(title)}</div>'
           f'<div class="pm-number">{number(pm25)} <span class="pm-unit">µg/m³</span></div>'
           f'<div class="pm-level">AQI {number(aqi,0)} · {escape(str(level))}</div></div>')


@st.cache_resource
def snapshot():
    return prepare_data()


@st.cache_data(ttl=3600, max_entries=1, show_spinner=False)
def updated_snapshot(_key):
    return refresh_data(snapshot(), _key)


def configured_key():
    key = os.environ.get('OPENAQ_API_KEY', '')
    try:
        return key or st.secrets.get('OPENAQ_API_KEY', '')
    except FileNotFoundError:
        return key


key = configured_key()
raw, _, _, stations, _ = snapshot()
today = pd.Timestamp.now(tz='Asia/Ho_Chi_Minh').date()
latest = pd.to_datetime(raw.datetime_utc, utc=True).max().tz_convert('Asia/Ho_Chi_Minh')
first_day = pd.to_datetime(raw.datetime_utc, utc=True).min().tz_convert('Asia/Ho_Chi_Minh').date() + timedelta(days=1)
with st.container(border=True):
    target = st.date_input('Chọn ngày cần dự báo', value=None, min_value=first_day,
                           max_value=today + timedelta(days=1), format='DD/MM/YYYY', key='target_day')
    st.caption('Chọn ngày, hệ thống sẽ tự cập nhật dữ liệu và tính toán dự báo.')
    if not key:
        st.caption(f'Nguồn dữ liệu lưu sẵn đến {latest:%d/%m/%Y %H:%M} (giờ Việt Nam).')

if target is None:
    st.session_state.pop('prediction', None)
    st.session_state.pop('attempted_target', None)
    st.session_state.pop('source_summary', None)
    st.info('Chọn một ngày để xem dự báo chất lượng không khí.')
else:
    # Date input is the target day; the notebook expects t = target minus one day.
    # A rerun can interrupt the spinner before a result or error is saved.
    # Only skip work when this date already has something to render.
    previous = st.session_state.get('prediction')
    has_result = previous is not None and previous[3] == target
    has_error = (st.session_state.get('attempted_target') == target
                 and bool(st.session_state.get('forecast_error')))
    if not has_result and not has_error:
        st.session_state.pop('prediction', None)
        st.session_state.pop('forecast_error', None)
        st.session_state.pop('source_summary', None)
        st.session_state.attempted_target = target
        with st.spinner('Đang cập nhật dữ liệu và tính toán dự báo…'):
            try:
                stage = 'refresh'
                data, status = snapshot(), None
                if key:
                    try:
                        data, status = updated_snapshot(key)
                    except Exception as exc:
                        logging.getLogger(__name__).warning('Live refresh failed: %s', type(exc).__name__)
                        status = {'results': [{'kind':'PM2.5','error':True,'module': getattr(exc, 'name', None) if isinstance(exc, ModuleNotFoundError) else None}]}
                live_latest = pd.to_datetime(data[0].datetime_utc, utc=True).max().tz_convert('Asia/Ho_Chi_Minh')
                st.session_state.source_summary = (live_latest, status)
                stage = 'forecast'
                result, weather, _ = forecast(pd.Timestamp(target) - pd.Timedelta(days=1),
                                               THRESHOLD, GAP, data=data)
                path = result[result.model.eq(DISPLAY_MODEL)].sort_values('step')
                if path.empty or path.date.iloc[-1] != pd.Timestamp(target):
                    raise RuntimeError('Ngày kết quả không khớp.')
                actual_latest = pd.to_datetime(data[0].datetime_utc, utc=True).max().tz_convert('Asia/Ho_Chi_Minh')
                st.session_state.prediction = (path, weather, status, target, actual_latest)
            except Exception as exc:
                # Do not expose request errors or credentials to visitors.
                logging.getLogger(__name__).warning('Forecast failed at %s: %s', stage, type(exc).__name__)
                message = str(exc)
                if message.startswith(('Thiếu ', 'Không có dữ liệu thực đo', 'Không có ngày hợp lệ')):
                    st.session_state.forecast_error = 'Dữ liệu thực đo chưa đủ cho ngày đã chọn theo điều kiện của notebook. Hãy chọn ngày gần bản ghi mới nhất hoặc thử lại sau.'
                else:
                    module = getattr(exc, 'name', '') if isinstance(exc, ModuleNotFoundError) else ''
                    module = module if module and all(part.isidentifier() for part in module.split('.')) else ''
                    code = f'{stage}-{type(exc).__name__}' + (f': {module}' if module else '')
                    st.session_state.forecast_error = f'Không thể hoàn tất dự báo cho ngày này (mã: {code}). Vui lòng thử lại sau.'
    if st.session_state.get('forecast_error'):
        st.warning(st.session_state.forecast_error)
        if 'source_summary' in st.session_state:
            last, details = st.session_state.source_summary
            st.caption(f'Bản ghi PM2.5 mới nhất đang có: {last:%d/%m/%Y %H:%M} (giờ Việt Nam).')
            for item in (details or {}).get('results', []):
                name = 'OpenAQ' if item.get('kind') == 'PM2.5' else 'Khí tượng'
                if item.get('error') or item.get('incomplete'):
                    st.caption(f'{name}: cập nhật chưa thành công hoặc chưa đầy đủ.')
                    module = item.get('module')
                    if module and all(part.isidentifier() for part in module.split('.')):
                        st.caption(f'Thư viện máy chủ chưa có: {module}.')
                else:
                    st.caption(f"{name}: nhận {item.get('records',0)} bản ghi.")
        if st.button('Thử lại', type='primary'):
            st.session_state.pop('attempted_target', None)
            st.rerun()

if target is not None and 'prediction' in st.session_state:
    path, weather, status, submitted, actual_latest = st.session_state.prediction
    if submitted == target:
        r = path.iloc[-1]
        sid = int(r.station_id)
        rows = stations.loc[stations.station_id.eq(sid)]
        name = str(rows['station_name'].iloc[0]) if len(rows) and 'station_name' in rows else str(sid)
        _, color, _, advice = PALETTE.get(r.level, ('', '#dce5e8', '#18333e', 'Theo dõi chất lượng không khí thực tế.'))
        with st.container(border=True):
            st.subheader(f'Dự báo ngày {target:%d/%m/%Y}')
            result_card('PM2.5 trung bình dự báo', r.pm25, r.aqi, r.level)
            st.caption(f'Trạm: {name} · Dữ liệu đến {actual_latest:%d/%m/%Y %H:%M}')
            if status and any(x.get('error') or x.get('incomplete') for x in status.get('results', [])):
                st.caption('Một số nguồn cập nhật chưa đầy đủ; kết quả sử dụng dữ liệu hợp lệ hiện có.')
            if target <= today:
                st.caption('Dự báo hồi cứu: ngày đích đã bắt đầu hoặc đã qua.')
        with st.container(border=True):
            st.subheader('Cảnh báo và lời khuyên')
            render(f'<div class="pm-risk" style="--aq:{color}"><b>{escape(str(r.level))}</b><br>{escape(advice)}</div>')
            st.caption('Nhóm nhạy cảm: trẻ em, người cao tuổi, thai phụ, người mắc bệnh tim hoặc phổi.')
        with st.container(border=True):
            st.subheader('Điều kiện khí tượng')
            for item in sorted(weather, key=lambda w: w.get('Vai_tro') != 'Ngày t+1'):
                label = 'Ngày dự báo' if item.get('Vai_tro') == 'Ngày t+1' else ('Ngày trước dự báo' if item.get('Vai_tro') == 'Ngày t' else 'Khí tượng trước 7 ngày')
                with st.expander(f"{label} · {pd.Timestamp(item['Ngày']):%d/%m/%Y}", expanded=item.get('Vai_tro')=='Ngày t+1'):
                    st.caption(f"Nguồn: {item.get('Nguồn','Chưa có dữ liệu')} · {item.get('Giờ đầy đủ','Chưa rõ')}/24 giờ")
                    fields = [('Nhiệt độ TB °C','Nhiệt độ trung bình','°C'),('Min °C','Thấp nhất','°C'),('Max °C','Cao nhất','°C'),('RH %','Độ ẩm','%'),('Mưa mm','Lượng mưa','mm'),('Áp suất hPa','Áp suất','hPa'),('Gió km/h','Tốc độ gió','km/h'),('Hướng độ','Hướng gió','°'),('U km/h','Thành phần gió U','km/h'),('V km/h','Thành phần gió V','km/h')]
                    values = [(label, number(item.get(k),1) + (' '+unit if pd.notna(item.get(k)) else '')) for k,label,unit in fields]
                    if any(pd.notna(item.get(k)) for k,_,_ in fields):
                        tiles(values)
                    else:
                        st.caption('Chưa có dữ liệu khí tượng đủ điều kiện.')
            st.caption('Khí tượng ngày dự báo chỉ để tham khảo; mô hình sử dụng đặc trưng ERA5 trễ 7 ngày.')
        with st.container(border=True):
            st.subheader('Đối chiếu dữ liệu thực đo')
            if pd.isna(r.actual):
                st.info('Chưa có số liệu thực đo đủ điều kiện cho ngày này.')
            else:
                actual_level = next((level for level,(band,*_) in PALETTE.items() if int(r.actual_aqi) <= int(band.split('–')[1])), 'Nguy hại')
                result_card('PM2.5 thực đo', r.actual, r.actual_aqi, actual_level)
                tiles([('Sai số tuyệt đối', number(r.abs_error)+' µg/m³'),
                       ('Sai số tương đối', number(r.relative_error_pct)+('%' if pd.notna(r.relative_error_pct) else '')),
                       ('Số giờ thực đo',number(r.actual_hours,0)+'/24 giờ'),
                       ('Chênh lệch AQI',number(r.aqi_diff,0))])
        with st.container(border=True):
            st.subheader('Diễn biến dự báo')
            for _, q in path.iterrows():
                _, bg, _, _ = PALETTE.get(q.level, ('', '#dce5e8', '#18333e', ''))
                label = 'Thực đo đầu vào' if q.step == 0 else ('Ngày cần dự báo' if q.date == r.date else 'Dự báo trung gian')
                render(f'<div class="pm-path" style="--aq:{bg}"><div><b>{q.date:%d/%m/%Y}</b><small>{label}</small></div><div><strong>{number(q.pm25)} µg/m³</strong><small>AQI {number(q.aqi,0)} · {escape(str(q.level))}</small></div></div>')
            csv = path[['date','source','pm25','aqi','level','actual','abs_error']].rename(columns={'date':'Ngày','source':'Nguồn','pm25':'PM2.5 dự báo','aqi':'AQI','level':'Mức độ','actual':'Thực đo','abs_error':'Sai số tuyệt đối'})
            st.download_button('Tải kết quả CSV', csv.to_csv(index=False).encode('utf-8-sig'), file_name=f'pm25_{target:%Y-%m-%d}.csv', mime='text/csv')

with st.container(border=True):
    st.subheader('Bảng phân mức VN_AQI')
    render('<div class="pm-legend">' + ''.join(
        f'<div class="pm-swatch" style="background:{bg};color:{fg}">{escape(level)}<small>{band}</small></div>'
        for level,(band,bg,fg,_) in PALETTE.items()) + '</div>')
    st.caption('AQI thành phần PM2.5 · Dự báo tham khảo, không phải cảnh báo chất lượng không khí chính thức.')
