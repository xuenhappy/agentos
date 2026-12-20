import json
from pathlib import Path
import itertools
from dataclasses import replace
import unittest
import working_bus as b

class BusTests(unittest.TestCase):
    def setUp(self):
        self.p=b.Pending("w",1,"check","A",2,6,"meter",52)
        self.r=b.Receipt("w",1,"check","A","meter",3,5,52)

    def test_account(self):
        r=b.demo()["window"]
        self.assertEqual(r["chosen"],["A","B","D"])
        self.assertEqual(r["left"],1)
        self.assertEqual(r["status"]["E"],"impossible")
        self.assertEqual(r["status"]["F"],"expired")

    def test_budgets_and_permutation(self):
        events=[b.Event(str(i),"a" if i%2 else "b",i,10,5) for i in range(1,6)]
        for cap in range(2,10):
            target=b.select(events,0,cap,{"a":2})
            for perm in itertools.permutations(events):
                ans=b.select(perm,0,cap,{"a":2})
                self.assertEqual(ans,target)
                out,queue=ans
                self.assertEqual(sum(int(i) for i in out["chosen"])+out["left"],cap)
                self.assertGreaterEqual(out["left"],0)
                self.assertTrue(all(x.wait==1 for x in queue))

    def test_boundaries(self):
        e=b.Event("one","a",1,10,1)
        self.assertEqual(b.select([e],10,1,{})[0]["chosen"],["one"])
        with self.assertRaises(ValueError): b.select([e,e],1,1,{})
        with self.assertRaises(ValueError): b.select([],1,1,{"a":2})
        with self.assertRaises(ValueError): b.select([replace(e,cost=0)],1,1,{})
        with self.assertRaises(ValueError): b.receive(self.p,replace(self.r,received=1))

    def test_stale_and_predicted(self):
        for k,v,c in [("thread","z","other"),("revision",0,"other"),
                      ("instance","B","other"),("action","a","other"),
                      ("kind","predicted","unverified"),("source","plan","unverified"),
                      ("received",7,"audit_only"),("measured",1,"audit_only")]:
            self.assertEqual(b.receive(self.p,replace(self.r,**{k:v})),(self.p,c))

    def test_receipts(self):
        p,code=b.receive(self.p,self.r)
        self.assertEqual(code,"closed")
        self.assertEqual(b.receive(p,self.r),(p,"duplicate"))
        self.assertEqual(b.receive(p,replace(self.r,value=49)),(p,"conflict"))
        self.assertEqual(b.receive(self.p,replace(self.r,value=49))[1],"revise")

    def test_replay(self):
        path=Path(__file__).resolve().parents[1]/"examples"/"working_bus.json"
        self.assertEqual(json.loads(path.read_text()),b.demo())
