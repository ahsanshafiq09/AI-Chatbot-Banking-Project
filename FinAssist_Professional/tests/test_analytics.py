import unittest
import tempfile
from pathlib import Path
from datetime import date
from banking import Bank
from analytics import summarize, shift_month, report_months, category_comparison, waterfall, management_csv

class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"timestamp":"2026-11-01", "amount":100000, "category":"Salary"},
            {"timestamp":"2026-11-03", "amount":-20000, "category":"Housing"},
            {"timestamp":"2026-12-01", "amount":350000, "category":"Salary"},
            {"timestamp":"2026-12-02", "amount":-100000, "category":"Housing"},
            {"timestamp":"2026-12-04", "amount":-50000, "category":"Groceries"},
        ]
        self.dec=summarize(self.rows,"2026-12")
        self.nov=summarize(self.rows,"2026-11")
    def test_open_close_reconciliation(self):
        self.assertEqual(self.dec["opening"],80000)
        self.assertEqual(self.dec["inflow"],350000)
        self.assertEqual(self.dec["outflow"],150000)
        self.assertEqual(self.dec["net"],200000)
        self.assertEqual(self.dec["closing"],280000)
        self.assertEqual(self.dec["opening"]+self.dec["net"],self.dec["closing"])
    def test_pie_share(self):
        self.assertAlmostEqual(sum(r["share"] for r in self.dec["spend"]),1)
        self.assertEqual(self.dec["spend"][0]["category"],"Housing")
        self.assertAlmostEqual(self.dec["outflow_ratio"],150000/350000)
    def test_waterfall(self):
        labels,measure,values,text = waterfall(self.dec)
        self.assertEqual(sum(values),self.dec["closing"])
        self.assertEqual(measure,["absolute","relative","relative","total"])
        self.assertEqual(text[-1],self.dec["closing"])
    def test_category_variance(self):
        results=category_comparison(self.dec,self.nov)
        self.assertEqual(results[0]["change"],80000)
        self.assertEqual(results[1]["change"],50000)
    def test_empty(self):
        empty=summarize([],"2026-12")
        self.assertIsNone(empty["outflow_ratio"])
        self.assertIsNone(empty["average_outflow"])
        self.assertEqual(empty["spend"],[])
        self.assertEqual(empty["closing"],0)
    def test_month_selection(self):
        self.assertEqual(shift_month("2026-01",-1),"2025-12")
        self.assertEqual(report_months(self.rows,date(2027,1,4)),["2027-01","2026-12","2026-11"])
    def test_export(self):
        result=management_csv(self.dec,self.nov)
        self.assertIn("2026-12,800.00,3500.00,1500.00,2000.00,2800.00,3",result)
        self.assertIn("Housing,1000.00,200.00,800.00",result)
    def test_live_demo(self):
        with tempfile.TemporaryDirectory() as temp:
            bank=Bank(Path(temp)/"demo.db")
            uid=bank.demo()
            month=date.today().strftime("%Y-%m")
            bank.deposit(uid,"15.50")
            account=bank.account(uid)
            self.assertEqual(summarize(bank.transactions(uid),month)["closing"],account["balance"])

if __name__=="__main__":
    unittest.main()
