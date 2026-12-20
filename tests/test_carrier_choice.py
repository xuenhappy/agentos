import unittest
from dataclasses import replace
from carrier_choice import options,choose,demo

class TestCarrierChoice(unittest.TestCase):
    def test_values(self):
        x=demo()
        self.assertEqual([r["winner"] for r in x["base"]],["online","online","body","body"])
        self.assertEqual(x["base"][2]['costs'],{"online":348,"body":308})
    def test_deadline(self):
        self.assertEqual(demo()["short"]["winner"],"body")
        self.assertIsNone(demo()["missed"]["winner"])
    def test_invalid(self):
        r=options()[0]
        for bad in (replace(r,quality=110),replace(r,costs=(0,)),replace(r,latency_ms=-1)):
            with self.assertRaises(ValueError):choose([bad],7)
        with self.assertRaises(ValueError): choose([r,r],1)
        with self.assertRaises(ValueError): choose([r],0)
    def test_filters(self):
        x=choose(options(),5)
        self.assertEqual(set(x["rejected"]["archive"]),{"permission","quality","error","fresh"})
        self.assertEqual(x["rejected"]["map"],["latest"])
    def test_tie(self):
        self.assertEqual(choose(reversed(options()),5)["winner"],"online")
    def test_maintenance(self):
        online,body=options()[1:3]
        body=replace(body,costs=(35,165,41,2,6,3,7))
        self.assertEqual(choose([online,body],6)['winner'],"online")
        self.assertIsNone(choose(options(),6,age=31)["winner"])

