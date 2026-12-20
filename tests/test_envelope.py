import json,unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from envelope import Permit,Request,Ledger,usable,run


class Protocol(unittest.TestCase):
    def test_endpoints_and_clock_error(self):
        for now in range(11):
            for slack in range(4):
                for duration in range(4):
                    truth=all(0<=u and u+duration<8 for u in range(now-slack,now+slack+1))
                    self.assertEqual(usable(0,8,now,slack,duration),truth)
    def test_multiple_callers(self):
        ledger=Ledger(Permit(1,0,8,4))
        with ThreadPoolExecutor(max_workers=6) as pool:
            got=list(pool.map(lambda i:ledger.reserve(Request(str(i),1,3,1),1,0),range(20)))
        self.assertEqual(got.count("reserved"),1)
        self.assertEqual(ledger.left,1)
    def test_recovery(self):
        ledger=Ledger(Permit(3,0,8,4))
        r=Request("a",3,2,1)
        self.assertEqual(ledger.reserve(r,1,1),"reserved")
        ledger.revoke(2)
        l=Ledger.recover(ledger.snapshot())
        self.assertEqual(l.reserve(r,3,1),"receipt:reserved")
        self.assertEqual(l.reserve(Request("b",3,1,1),3,1),"revoked")
        self.assertEqual(l.left,2)
        with self.assertRaises(ValueError):
            l.reserve(Request("a",3,1,1),4,1)
        with self.assertRaises(ValueError):
            l.reserve(r,1,1)
        snap=json.loads(ledger.snapshot())
        snap["events"][0]["after"]=4
        with self.assertRaises(ValueError):
            Ledger.recover(json.dumps(snap))
    def test_invalid(self):
        ledger=Ledger(Permit(1,0,8,4))
        self.assertEqual(ledger.reserve(Request("a",0,3,1),1,1),"wrong_version")
        self.assertEqual(ledger.reserve(Request("b",1,3,1),6,1),"outside_window")
        with self.assertRaises(ValueError):
            Request("x",1,-1,1)
        with self.assertRaises(ValueError):
            Request("x",1,1,1,True,(0,0))
    def test_text(self):
        sample=run()
        self.assertEqual(sample['legal'],[1,2,3,4,5])
        self.assertEqual(sample['windows'],[997,-9,48])
        self.assertEqual(sample['decisions'],['reserved','receipt:reserved','budget','prohibited','review','revoked'])
        self.assertEqual(sample['remaining'],1)
        self.assertEqual(sample,json.loads((Path(__file__).resolve().parents[1]/'examples/envelope.json').read_text()))
