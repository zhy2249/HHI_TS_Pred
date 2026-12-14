"""Exhaust the observable two-edge and context domain."""
from itertools import product
import unittest
from ts_r133_trials import ARMS,BORDERS,classify,features,response


class Masks(unittest.TestCase):
    def test_domain(self):
        keys={}
        for l,t,k in product(range(-1,4),range(-1,4),range(3)):
            e,g=classify(l,t,k)
            self.assertEqual((e,g),classify(t,l,k))
            edges=[a for a in (l,t) if a>=0]
            if k>sum(a%2 for a in edges):
                self.assertEqual(g,(0,0,0))
                continue
            self.assertEqual(g[1],len(edges)-k)
            self.assertLessEqual(e,g[1])
            self.assertLess(g[2],28)
            if g[2]:
                key=len(edges),k,sum(a//2 for a in edges)
                self.assertEqual(keys.setdefault(g[2],key),key)

    def test_no_variance(self):
        bank=[dict(v=0)]
        for j in range(512):
            self.assertEqual(response(bank,-3900,0,2,j),j)

    def test_persistence(self):
        for l,t,k in product(range(-1,4),range(-1,4),range(3)):
            (a,b,c),g=features(l,t,k,BORDERS)
            self.assertEqual(features(t,l,k,BORDERS),((a,b,c),g))
            self.assertEqual(a+b,2*c)
            e,h=classify(l,t,k)
            self.assertEqual(g,(h[2],)*3)
            self.assertEqual(features(l,t,k,ARMS),((e,)*3,h))
            if a!=b:
                self.assertGreaterEqual(min(l,t),0)
                self.assertEqual(l%2+t%2,1)
                self.assertEqual(l//2+t//2,1)

    def test_invalid(self):
        for args in [(-2,1,0),(0,4,0),(2,3,3)]:
            with self.assertRaises(ValueError):classify(*args)
