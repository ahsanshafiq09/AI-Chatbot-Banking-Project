import unittest, tempfile
from pathlib import Path
from banking import init_db, account, history, register, login, transact, pennies
from assistant import answer, predict

class BankingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"test.db"
        init_db(self.db)
        self.uid=login("demo@finassist.local","DemoBank123!",self.db)
    def tearDown(self): self.tmp.cleanup()
    def test_login(self):
        self.assertTrue(self.uid)
        self.assertIsNone(login("demo@finassist.local","wrong",self.db))
    def test_register(self):
        uid=register("Test User","test@example.com","password1234",self.db)
        self.assertEqual(uid,login("test@example.com","password1234",self.db))
        self.assertEqual(account(uid,self.db)["balance"],0)
    def test_deposit_withdraw(self):
        before=account(self.uid,self.db)["balance"]
        self.assertEqual(transact(self.uid,"Deposit","100.00",path=self.db),before+10000)
        self.assertEqual(transact(self.uid,"Withdrawal","10.25",path=self.db),before+8975)
    def test_transfer_atomic(self):
        before=account(self.uid,self.db)["balance"]
        recipient=register("Recipient","other@example.com","password5678",self.db)
        target=account(recipient,self.db)["account"]
        transact(self.uid,"Transfer","20.00",destination=target,path=self.db)
        self.assertEqual(account(recipient,self.db)["balance"],2000)
        self.assertEqual(account(self.uid,self.db)["balance"],before-2000)
        self.assertEqual(history(recipient,self.db)[-1]["amount"],2000)
    def test_reject_invalid(self):
        before=account(self.uid,self.db)["balance"]
        for value in ["-1","0","1.001","nan","inf","abc"]:
            with self.assertRaises(ValueError): pennies(value)
        with self.assertRaises(ValueError): transact(self.uid,"Withdrawal","999999",path=self.db)
        with self.assertRaises(ValueError): transact(self.uid,"Transfer","1",destination="invalid",path=self.db)
        self.assertEqual(account(self.uid,self.db)["balance"],before)
    def test_assistant(self):
        self.assertEqual(predict("What is my balance?"),"balance")
        self.assertEqual(predict("How much did I spend?"),"spending")
        self.assertEqual(predict("Show recent transactions"),"history")
        self.assertIn("available balance",answer("What is my balance?",account(self.uid,self.db),history(self.uid,self.db)))

if __name__=="__main__": unittest.main()
