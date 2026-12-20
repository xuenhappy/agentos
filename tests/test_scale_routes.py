from itertools import product
import unittest
from scale_routes import Gate, DATA, ITEMS, select, Offer


class ScaleRoutes(unittest.TestCase):
    def test_exhaustive(self):
        for capacity in range(12):
            answer = max(sum(x.utility*b for x,b in zip(ITEMS,mask))
                         for mask in product((0,1), repeat=3)
                         if sum(x.cost*b for x,b in zip(ITEMS,mask)) <= capacity)
            self.assertEqual(select(ITEMS,capacity)[0], answer)
        self.assertEqual(select(ITEMS[::-1], 6), (12, ("b","c")))
        with self.assertRaises(ValueError):
            select(ITEMS*2, 8)
        self.assertEqual(select([Offer("x",1,3)], 3), (3, ("x",)))

    def test_route(self):
        gate = Gate()
        actions = [gate.update(r) for r in DATA]
        self.assertEqual([i+1 for i,x in enumerate(actions) if x in ("open","close")], [5,10])

    def test_emergency(self):
        gate = Gate()
        self.assertEqual(gate.update(None, emergency=True), "protect")
        self.assertEqual([gate.update(x) for x in [2,2,None,2]], ["global","global","unknown","global"])
