import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class DashboardSmokeTest(unittest.TestCase):
    def test_dashboard_renders(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.metric), 4)
        self.assertEqual(app.metric[2].value, "2,400")

    def test_empty_filter(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
        app.multiselect[0].set_value([]).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[2].value, "0")
