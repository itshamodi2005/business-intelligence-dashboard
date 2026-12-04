import unittest
from analytics import create_database,report,REGIONS,PRODUCTS
class ReportTests(unittest.TestCase):
    def setUp(self):
        self.db = create_database(n=200)
        self.categories = [x[0] for x in PRODUCTS]
    def tearDown(self):
        self.db.close()
    def test_totals_reconcile(self):
        t,m,c,r,d = report(self.db,"2025-01-01","2025-12-31",REGIONS,self.categories)
        self.assertEqual(t["orders"],200)
        self.assertAlmostEqual(t["revenue"],d.revenue.sum())
        self.assertAlmostEqual(t["profit"],m.profit.sum())
        self.assertAlmostEqual(t["revenue"],c.revenue.sum())
        self.assertAlmostEqual(t["revenue"],r.revenue.sum())
    def test_filter(self):
        t,m,c,r,d = report(self.db,"2025-01-01","2025-12-31",["North"],self.categories)
        self.assertTrue((d.region=="North").all())
        self.assertEqual(t["orders"],len(d))
    def test_empty(self):
        t,*_ = report(self.db,"2025-01-01","2025-12-31",[],self.categories)
        self.assertEqual(t["orders"],0)
        self.assertEqual(t["margin"],0)
    def test_parameterization(self):
        t,*_ = report(self.db,"2025-01-01","2025-12-31",["' OR 1=1 --"],self.categories)
        self.assertEqual(t["orders"],0)
    def test_invalid_dates(self):
        with self.assertRaises(ValueError):
            report(self.db,"2025-12-31","2025-01-01",REGIONS,self.categories)
