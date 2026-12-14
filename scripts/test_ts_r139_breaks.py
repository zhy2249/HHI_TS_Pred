from itertools import product
import unittest
from ts_r139_breaks import key,codes,schedule,projection


class Forced(unittest.TestCase):
    def test_possible_assignments(self):
        for l,t,k in product(range(4),range(4),range(3)):
            g,m,x=key(l,t,k)
            if g<0:continue
            possible=[max(0,a-l//2)+max(0,b-t//2)
                      for a in range(l%2+1) for b in range(t%2+1) if a+b==k]
            self.assertEqual(x,min(possible))
            self.assertLessEqual(m,x)
            self.assertEqual(codes(l,t,k),codes(t,l,k))
            if x>m:
                self.assertEqual((k,m,l%2+t%2,l//2+t//2),(1,0,1,1))

    def test_masks(self):
        for l,t,k in product(range(-1,4),range(-1,4),range(3)):
            if min(l,t)<0 or k==0:self.assertEqual(codes(l,t,k),(0,)*4)

    def test_rows(self):
        cells=schedule(50719786508,76551036875)
        for j in range(512):
            a,b,c,d,e=[projection(x,y,j) for x,y in cells]
            self.assertEqual(j,a)
            self.assertTrue(0<=d<=c<=b<=j)
            self.assertTrue(d<=e<=b)
