import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from forecast_engine import ROOT, MODELS, forecast, prepare_data, namespace
from tempfile import TemporaryDirectory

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
