import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from forecast_engine import ROOT, MODELS, forecast, prepare_data, namespace
from tempfile import TemporaryDirectory
from unittest.mock import patch
import forecast_engine

class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = prepare_data()

    def test_features(self):
        self.assertEqual(len(self.data[-1]),37)
        self.assertNotIn('target_pm25_t1',self.data[-1])

    def test_bad_threshold(self):
        with self.assertRaises(ValueError):
            forecast('2026-11-22',25,data=self.data)

    def test_bad_gap(self):
        with self.assertRaises(ValueError):
            forecast('2026-11-22',gap=8,data=self.data)

    def test_merge_api_and_csv_timestamps(self):
        old = pd.DataFrame({'station_id':[3276359,3276359], 'sensor_id':[1,1],
                            'datetime_utc':['2026-12-02 00:00:00+00:00','2026-12-02T01:00:00Z'],
                            'value':[10.,11.]})
        new = pd.DataFrame({'station_id':[3276359,3276359], 'sensor_id':[1,1],
                            'datetime_utc':[pd.Timestamp('2026-12-02T01:00:00Z'),pd.Timestamp('2026-12-11T00:00:00Z')],
                            'value':[12.,13.]})
        with TemporaryDirectory() as work:
            merge = namespace(self.data, work)['up_merge']
            result = merge(old, new, ['station_id','sensor_id','datetime_utc'])
        self.assertEqual(len(result), 3)
        self.assertEqual(result.value.tolist(), [10.,12.,13.])
        self.assertEqual(result.datetime_utc.max(), pd.Timestamp('2026-12-11T00:00:00Z'))

    def test_live_refresh_and_recent_forecast_with_mock_sources(self):
        # Synthetic observations are used ONLY in tests; never in the web application.
        # Exercise actual notebook refresh, merge, source selection and model training.
        original_namespace = namespace
        times = pd.date_range('2026-12-03', '2026-12-11', freq='h', tz='UTC', inclusive='left')

        def mock_namespace(data, work):
            ns = original_namespace(data, work)
            def fetch_hours(client, sensor_id, station_id, *args, **kwargs):
                rows = pd.DataFrame({
                    'station_id': station_id, 'sensor_id': sensor_id,
                    'datetime_utc': times,
                    'datetime_to_utc': times + pd.Timedelta(hours=1),
                    'interval_evidence': 'API_PERIOD_FROM_TO',
                    'pm25': 25. + np.arange(len(times)) % 17,
                    'unit': 'µg/m³', 'parameter': 'pm25',
                })
                return rows, {'incomplete_chunks': []}
            ns['OpenAQClient'].fetch_sensor_hours = fetch_hours
            ns['OpenMeteoClient'].fetch_hourly_weather = lambda *a, **k: (pd.DataFrame(), {'failed_chunks':0})
            return ns

        with patch.object(forecast_engine, 'namespace', side_effect=mock_namespace):
            updated, status = forecast_engine.refresh_data(self.data, 'test-only-not-a-real-key')
        self.assertTrue(all(not row['error'] for row in status['results']))
        self.assertGreaterEqual(updated[0].datetime_utc.max(), times.max())
        self.assertLess(self.data[0].datetime_utc.max(), times.max())
        result, _, _ = forecast('2026-12-10', 12, 4, data=updated, include_weather=False)
        end = result[result.date.eq(pd.Timestamp('2026-12-11'))]
        self.assertEqual(set(end.model), set(MODELS))
        self.assertTrue(np.isfinite(end.pm25).all())

    def test_reference(self):
        files=list((ROOT/'results/part_D/D4/D4_08_DU_BAO').glob('forecast_*.csv'))
        saved=pd.read_csv(files[0]); saved=saved[saved.step.eq(1)].sort_values('model')
        result,_,_=forecast('2026-11-22',12,4,data=self.data,include_weather=False)
        end=result[result.step.eq(1)].sort_values('model')
        self.assertEqual(set(end.model),set(MODELS))
        self.assertTrue(end.date.eq(pd.Timestamp('2026-11-23')).all())
        np.testing.assert_allclose(end.pm25,saved.pm25,atol=0.01,rtol=0)
        np.testing.assert_array_equal(end.aqi,saved.aqi)

if __name__=='__main__': unittest.main()
