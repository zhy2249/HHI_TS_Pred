from fractions import Fraction
from itertools import product
import unittest
from ts_r126_envelope import endpoint,opt,PRICE
from ts_r126_freeze import compact


def change(pair,base,target):
    a,b=pair
    w=(2*base+1)*a
    v=(1023-2*base)*b
    return Fraction(w*(PRICE[target][1]-PRICE[base][1])+v*(PRICE[target][0]-PRICE[base][0]),w+v)


class EnvelopeTests(unittest.TestCase):
    def test_directional_minimax(self):
        for a,b in (((1,2),(2,3)),((5,4),(9,7)),((3,4),(1,10)),((100,1),(2,1))):
            m=endpoint(a,b)
            for j in (0,1,128,255,256,329,510,511):
                q=opt(*m,j)
                choices=range(j,512) if m[0]>m[1] else range(j+1)
                self.assertIn(q,choices)
                loss=lambda k:max(change(a,j,k),change(b,j,k))
                self.assertEqual(loss(q),min(map(loss,choices)))
                self.assertLessEqual(loss(q),0)
                for u,v in product((1,7),repeat=2):
                    x=(u*a[0]+v*b[0],u*a[1]+v*b[1])
                    self.assertLessEqual(change(x,j,q),loss(q))

    def test_crossing(self):
        for pair in (((1,2),(3,2)),((2,2),(3,1)),((2,1),(1,1))):
            self.assertEqual(endpoint(*pair),(1,1))

    def test_compressed_bounds(self):
        rows=[[list(range(512)) for _ in range(6)] for _ in range(14)]
        rows[0][1][0]=127
        route,data=compact(rows)
        self.assertEqual(len(data),2)
        self.assertEqual(data[route[0][1]][0],127)
        for bad in (128,-1,512):
            rows[0][1][0]=bad
            with self.assertRaises(ValueError):compact(rows)


if __name__=='__main__':unittest.main()
