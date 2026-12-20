import unittest
from reference_exchange import metric_driver, named_driver, compare

class TestContracts(unittest.TestCase):
    def run_pair(self, expected, now=1200, grant=True, writer=True, **opts):
        meta=dict(major=1,frame="body-v1",clock="bench-ms",stamp_ms=1000,
                  until_ms=1300,status="observed",quality="fine",
                  limits=frozenset(["collision","thermal"]))
        meta.update(opts)
        a=metric_driver(dict(meta=meta,xyz=(1250,-50,0)))
        b=named_driver(dict(meta=meta,point=dict(up="0",left="-0.05",forward="1.25")))
        self.assertEqual(a,b)
        for state in [a,b]:
            self.assertEqual(compare(state, now,grant,writer),expected)

    def test_compatible(self):
        self.run_pair("compatible")
        self.run_pair("compatible",now=1000)
        self.run_pair("limited",quality=None)

    def test_time(self):
        for now in [999,1300,1301]:
            self.run_pair("reject-time",now=now)
        self.run_pair("reject-frame-clock",frame="camera")
        self.run_pair("reject-frame-clock",clock="other")

    def test_boundary(self):
        self.run_pair("reject-version",major=2)
        self.run_pair("reject-evidence",status="predicted")
        self.run_pair("reject-constraint",limits=frozenset(["collision"]))
        self.run_pair("reject-authority",grant=False)
        self.run_pair("reject-authority",writer=False)

    def test_zero_and_missing(self):
        meta=dict(major=1,frame="body-v1",clock="bench-ms",stamp_ms=0,
                  until_ms=1,status="observed",quality="fine",
                  limits=frozenset(["collision","thermal"]))
        for point,result in [((0,0,0),"compatible"),(None,"reject-evidence")]:
            s=metric_driver(dict(meta=meta,xyz=point))
            self.assertEqual(compare(s,0,True,True),result)

    def test_unrepresentable(self):
        for v in [".00001","NaN",1.25,"-Infinity", "1e100"]:
            with self.assertRaises(ValueError):
                named_driver(dict(point=dict(up="0",left="0",forward=v)))
        with self.assertRaises(ValueError):
            metric_driver(dict(xyz=(True,0,0)))
