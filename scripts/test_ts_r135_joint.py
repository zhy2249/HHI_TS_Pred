"""Joint border model, integer projection and pricing regression checks."""
import unittest
from collections import Counter
from ts_r135_joint import CASES,index,solve,nearest
from ts_r135_gap import estimate


class Joint(unittest.TestCase):
    def test_index(self):
        self.assertEqual([index(*x) for x in CASES],list(range(75)))
        for key in [(-2,0,0),(2,4,1),(3,3,3)]:
            with self.assertRaises(ValueError):index(*key)

    def test_loss(self):
        for a,b,c in [(4,1,5),(9,0,6),(5,3,7)]:
            for f in range(-8,9):
                for g in range(-8,9):
                    try:_,_,u,w=solve(a,b,c,f,g)
                    except ValueError:continue
                    loss=lambda x,y:a*x*x+2*b*x*y+c*y*y-2*(f*x+g*y)
                    self.assertEqual(loss(u,w),min(loss(x,y) for x in range(-6,7) for y in range(-6,7)))

    def test_singular(self):
        with self.assertRaises(ValueError):solve(1,1,1,1,1)
        self.assertEqual(nearest(-3,2),-1)

    def test_zero_delta(self):
        hist=Counter({(a,b,k,j,y):1 for a,b,k in CASES for j in (0,1,510,511) for y in (0,1)})
        r=estimate('test','raw',hist,[0]*75)
        self.assertEqual(r['events'],600)
        for key in ('quadratic','rational','grid','actual'):self.assertEqual(r[key],0)
