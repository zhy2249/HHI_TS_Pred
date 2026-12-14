"""Allocation checks independent of the closed-form four-factor formula."""
from itertools import permutations
import unittest
from ts_curve_attribution import shares


class Curves(unittest.TestCase):
    def test_all_arrival_orders(self):
        for values in ([mask**3-7*mask for mask in range(16)],
                       [int((mask&5)==5)-int((mask&6)>0) for mask in range(16)]):
            totals=[0]*4
            for order in permutations(range(4)):
                mask=0
                for i in order:
                    end=mask|(1<<i)
                    totals[i]+=values[end]-values[mask]
                    mask=end
            self.assertEqual(totals,[2*v for v in shares(values)])
            self.assertEqual(sum(totals),24*(values[-1]-values[0]))

    def test_null_factors(self):
        for k in range(4):
            delta=shares([int(mask&(1<<k)>0) for mask in range(16)])
            self.assertEqual(delta,[12*int(i==k) for i in range(4)])

    def test_unclosed_cube(self):
        with self.assertRaises(ValueError):shares(list(range(15)))
