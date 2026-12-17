import unittest
import sys
from datetime import date
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from streamlit.testing.v1 import AppTest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import forecast_engine

class AppSmokeTest(unittest.TestCase):
    def app(self):
        return AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'streamlit_app.py'), default_timeout=60)

    def test_date_only_form(self):
        app = self.app().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.date_input), 1)
        self.assertEqual(app.date_input[0].label, 'Chọn ngày cần dự báo')
        self.assertIsNone(app.date_input[0].value)
        self.assertEqual(len(app.slider), 0)
        self.assertEqual(len(app.number_input), 0)
        self.assertEqual(len(app.selectbox), 0)
        self.assertEqual(len(app.checkbox), 0)

    def test_auto_forecast_uses_selected_target(self):
        path = pd.DataFrame([
            dict(model='Lasso',date=pd.Timestamp('2026-11-22'),step=0,station_id=3276359,
                 source='Thực đo',pm25=27.39,aqi=74,level='Trung bình',actual=27.39,abs_error=0),
            dict(model='Lasso',date=pd.Timestamp('2026-11-23'),step=1,station_id=3276359,
                 source='Dự báo',pm25=30.63,aqi=81,level='Trung bình',actual=float('nan'),abs_error=float('nan')),
        ])
        with patch.object(forecast_engine,'forecast',return_value=(path,[],None)) as mock:
            app = self.app().run()
            app.date_input[0].set_value(date(2026,11,23)).run()
            self.assertEqual(len(app.exception), 0)
            mock.assert_called_once()
            self.assertEqual(mock.call_args.args[:3], (pd.Timestamp('2026-11-22'),12,4))
            self.assertTrue(any('Dự báo ngày 23/11/2026' in x.value for x in app.subheader))
            self.assertTrue(any('30,63' in x.value and '#ffff00' in x.value for x in app.markdown))
            self.assertEqual(len(app.selectbox), 0)

    def test_export_preserves_model_and_missing_actual(self):
        from io import BytesIO
        from forecast_engine import forecast_csv
        row = dict(date='2026-11-23', source='Dự báo', pm25=30.63, aqi=81,
                   level='Trung bình', actual=None, abs_error=None, model='Lasso')
        content = forecast_csv(pd.DataFrame([row]))
        self.assertTrue(content.startswith(b'\xef\xbb\xbf'))
        table = pd.read_csv(BytesIO(content))
        self.assertEqual(table.loc[0, 'Mô hình'], 'Lasso')
        self.assertEqual(table.loc[0, 'Ngày'], '2026-11-23')
        self.assertEqual(table.loc[0, 'AQI'], 81)
        self.assertTrue(table[['Thực đo', 'Sai số tuyệt đối']].isna().all().all())

    def test_wrong_day_is_rejected_and_can_retry(self):
        wrong = pd.DataFrame([dict(model='Lasso', date=pd.Timestamp('2026-11-21'), step=1)])
        with patch.object(forecast_engine, 'forecast', return_value=(wrong, [], None)) as mock:
            app = self.app().run()
            app.date_input[0].set_value(date(2026, 11, 24)).run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(app.warning)
            self.assertFalse(app.get('download_button'))
            self.assertEqual(app.button[0].label, 'Thử lại')
            app.button[0].click().run()
            self.assertEqual(mock.call_count, 2)
            self.assertFalse(app.get('download_button'))
