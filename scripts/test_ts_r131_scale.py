from types import SimpleNamespace
import unittest

from ts_r85_fit import group
from ts_r131_scale import step,weights
from ts_r131_wire import frozen,counters,histogram


class EndpointTests(unittest.TestCase):
    def test_directions(self):
        for d in (1,2,4,16):
            for l in (0,2):
                for r in (0,3):
                    g=group(SimpleNamespace(dl=d,dr=d,left=l,right=r))
                    w=weights(g)
                    self.assertEqual(sum(w[:3]),1)
                    self.assertEqual(w[3],(l==0)+(r==0))
                    self.assertEqual(w[4],(r==0) if d==1 else w[3])
        self.assertEqual(group(SimpleNamespace(dl=2,dr=4)),7)

    def test_history(self):
        params=(15092,7148,1913,7165,7041)
        bank={}
        self.assertEqual(step(bank,7,6,3,params),(0,0,[3]*5))
        self.assertFalse(bank)
        for g in range(7):
            a,b,rows=step(bank,g,3,399,params)
            self.assertEqual(b,64*3*a)
            self.assertEqual(rows,[399]*5)
        for g in range(7):
            _,_,rows=step(bank,g,9,399,params)
            for v,q in zip(weights(g),rows):
                if v:self.assertGreater(q,399)
                else:self.assertEqual(q,399)
        for k in [0,10]:
            for j in range(512):
                a,_,rows=step({2:(1<<49,1<<53)},2,k,j,params)
                self.assertLess(a,1<<19)
                self.assertEqual(rows,[j]*5)

    def test_bypass_and_tuple(self):
        e=(1,5,27,0,0,16,8,0,0,0,7,7,78,0,0,78,1,78,0)
        s=' '.join(map(str,e))
        m,t=frozen()
        self.assertEqual(counters(s,m,t,'per_quiet')['delta_q15'],0)
        self.assertTrue(histogram(s,None))
        for k,bad in ((7,2),(10,0),(11,2),(16,2)):
            x=list(e);x[k]=bad
            with self.assertRaises(ValueError):histogram(' '.join(map(str,x)),None)


if __name__=='__main__':unittest.main()
