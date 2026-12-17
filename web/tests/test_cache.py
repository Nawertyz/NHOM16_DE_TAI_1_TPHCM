import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from threading import Event
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import forecast_engine as engine


class CacheTests(unittest.TestCase):
    day = date(2026, 12, 14)

    def test_corrected_measurement_invalidates_daily_result(self):
        frame = pd.DataFrame({'pm25': [1., 3.]})
        daily = engine._Memo(2).wrap(lambda df: df.copy())
        returned = daily(frame)
        returned.iloc[0, 0] = 9.
        self.assertEqual(returned.iloc[0, 0], 9.)
        self.assertEqual(daily(frame).iloc[0, 0], 1.)
        frame.iloc[0, 0] = 2.
        self.assertEqual(daily(frame).iloc[0, 0], 2.)

    def prediction(self, target, marker):
        rows = pd.DataFrame([dict(model='Lasso', date=pd.Timestamp(target))])
        return rows, [], marker

    def test_errors_retry_and_new_batch_recomputes(self):
        with patch.object(engine, 'forecast', side_effect=[ValueError(), self.prediction(self.day, 1), self.prediction(self.day, 2)]) as fn:
            batch = engine.ForecastBatch(None, None, self.day, 12, 4)
            with self.assertRaises(ValueError):
                batch.predict(self.day)
            self.assertEqual(batch.predict(self.day)[2], 1)
            self.assertEqual(batch.predict(self.day)[2], 1)
            fresh = engine.ForecastBatch(None, None, self.day, 12, 4)
            self.assertEqual(fresh.predict(self.day)[2], 2)
            self.assertEqual(fn.call_count, 3)

    def test_precompute_two_dates_once(self):
        ready = Event()
        def run(t, *args, **kwargs):
            if t.date() == self.day:
                ready.set()
            return self.prediction(t + timedelta(days=1), t.date())
        with patch.object(engine, 'refresh_data', return_value=(None, {})), \
                patch.object(engine, 'forecast', side_effect=run) as fn:
            batch = engine.ForecastBatch(None, 'test', self.day, 12, 4)
            self.assertTrue(ready.wait(5))
            self.assertEqual(batch.predict(self.day)[2], self.day - timedelta(days=1))
            self.assertEqual(batch.predict(self.day + timedelta(days=1))[2], self.day)
            self.assertEqual(fn.call_count, 2)
