import unittest
import sys
from pathlib import Path
from streamlit.testing.v1 import AppTest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

class AppSmokeTest(unittest.TestCase):
    def test_form_loads(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'streamlit_app.py'), default_timeout=60)
        app.run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.date_input), 1)
        self.assertEqual(app.slider[0].value, 12)
        self.assertEqual(app.number_input[0].value, 4)
