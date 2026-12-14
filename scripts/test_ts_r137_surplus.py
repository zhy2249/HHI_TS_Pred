import unittest
from itertools import product
from ts_r137_surplus import signal,clamp,LIMIT
from ts_r138_incidence import key,factors,maprow


class Votes(unittest.TestCase):
    def test_clamp(self):
        self.assertEqual(clamp(1,2),(1,1))
        self.assertEqual(clamp(6,5),(6,5))
        self.assertEqual(clamp(3,2),LIMIT)
        with self.assertRaises(ValueError):clamp(0,10)

    def test_masks(self):
        for l,t,k in product(range(-1,4),range(-1,4),range(3)):
            f=sum(m//2 for m in [l,t] if m>=0)
            d=signal(l,t,k)
            self.assertEqual(d,f-k-int(f>k)+int(f<k))
            s,i=key(l,t,k)
            self.assertEqual(key(t,l,k),(s,i))
            if s<0:continue
            self.assertEqual(k,2*s)
            self.assertEqual(i,abs(k-f)-1)
            self.assertIn(i,(0,1))
            self.assertGreaterEqual(min(l,t),0)

    def test_factorization(self):
        for p in [(123,845),(1,1),(32991,12098)]:
            parts=[factors([p,(512,512)],i) for i in range(2)]
            self.assertEqual(sum(a for _,(a,b),_ in parts),sum(b for _,(a,b),_ in parts))
            for (a,b),(x,y),(u,v) in parts:
                self.assertEqual(a*x*v,b*y*u)
                self.assertLess(maprow(511,0,(x,y)),512)
                self.assertEqual(maprow(1,1,(x,y)),maprow(1,0,(y,x)))
