import unittest
import pandas as pd
from retail_benchmark import analyze,COLUMNS

class RetailTests(unittest.TestCase):
    def test_accounting_reconciliation(self):
        rows=[("1",2,"2011-01-01",2.5,"UK"),
              ("1",1,"2011-01-01",1.005,"UK"),
              ("C2",-1,"2011-02-01",2.5,"UK"),
              ("3",1,"2011-02-01",-1,"UK"),
              ("C4",1,"2011-02-01",2,"UK"),
              ("5",1,"2011-02-01",1,"France")]
        report=analyze(pd.DataFrame(rows,columns=COLUMNS))
        self.assertEqual(report["included_rows"],4)
        self.assertEqual(report["excluded_rows"],2)
        self.assertEqual(report["positive_invoices"],2)
        self.assertEqual(report["positive_value_pence"],701)
        self.assertEqual(report["negative_value_pence"],250)
        self.assertEqual(report["net_line_value_pence"],451)
        self.assertEqual(sum(r["net_pence"] for r in report["monthly"]),451)
    def test_empty(self):
        report=analyze(pd.DataFrame(columns=COLUMNS))
        self.assertEqual(report["net_line_value_pence"],0)
        self.assertEqual(report["included_rows"],0)
