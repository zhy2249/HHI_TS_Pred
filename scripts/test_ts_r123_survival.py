"""Exercise the exact nonnegative two-slope solver, including collinearity and active boundaries."""
from fractions import Fraction
from itertools import product
import unittest
from ts_r123_survival import M,solve,features,counter


class SolverTests(unittest.TestCase):
    def test_stationarity(self):
        n=0
        for a,c,b in product(range(4),range(4),range(-3,4)):
            if b*b>a*c:continue
            # Build residual moments in the range of the Gram matrix.
            # The common multiplier keeps each integer response within its verified profile.
            for x,y in product(range(-2,3),repeat=2):
                u=a*x+b*y
                v=b*x+c*y
                m=solve(a*M,b*M,c*M,u,v)
                d,p,q=m['solution']
                k=Fraction(p,d);l=Fraction(q,d)
                fx=a*k+b*l-u;fy=b*k+c*l-v
                self.assertGreaterEqual(min(k,l,fx,fy),0)
                self.assertEqual(k*fx+l*fy,0)
                self.assertLessEqual(abs(k-m['joint'][0]),Fraction(1,2))
                self.assertLessEqual(abs(l-m['joint'][1]),Fraction(1,2))
                n+=1
        self.assertGreater(n,1000)

    def test_rank_one_and_zero(self):
        self.assertEqual(solve(0,0,0,0,0)['joint'],[0,0])
        z=solve(M,M,M,1,1)
        self.assertEqual(sum(z['joint']),1)
        self.assertEqual(solve(2*M,0,2*M,1,-2)['joint'],[1,0])
        with self.assertRaises(ValueError):solve(1,2,1,1,1)

    def test_site_encoding(self):
        # Chroma rectangle in a 4:2:0 picture. Upper six history bits must not alter the two luma survival counts.
        j=100
        v=(2*j+1)*(1023-2*j)
        p=(0,1,0,0,0,4,4,8,8,0,0,2,2,4,3,2,v,v*192,v*128)
        e=p+(0,1,2,2,j,1,j,0)
        altered=p+(252,253,254,254,j,1,j,0)
        self.assertEqual(features(e),features(altered))
        self.assertEqual(counter(' '.join(map(str,e)),[[1,1]]*3)['changed'],0)
        with self.assertRaises(ValueError):features(p+(0,1,1,2,j,1,j,0))


if __name__=='__main__':
    unittest.main()
