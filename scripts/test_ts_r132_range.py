"""Independent direct-cost checks for the CABAC single-step certificate."""
import unittest

from ts_r132_range import potential,cap,UNIT


class TestRange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.logs=potential()
        cls.upper,cls.extra=cap(cls.logs)

    def test_exact_shifts(self):
        self.assertEqual(self.logs[1],0)
        for r in range(1,257):
            self.assertEqual(self.logs[2*r]-self.logs[r],32768)

    def test_step_extremes(self):
        self.assertEqual(len(self.upper),256)
        self.assertGreater(self.extra,0)
        self.assertEqual(UNIT,2**25)
        for m in (0,1,2,31,127,254,255):
            best=0
            for r in range(64,511):
                w=1+r*m//512
                self.assertIn(w,range(1,(r+1)//2+1))
                def cost(x):
                    return ((2*m+1)*(self.logs[r]-self.logs[x])+
                            (1023-2*m)*(self.logs[r]-self.logs[r-x]))
                choices=[x for x in (w-1,w,w+1) if 2*x<=r+1 and x>0]
                delta=cost(w)-min(map(cost,choices))
                self.assertLessEqual(delta,self.upper[m]+(self.extra if r<256 else 0))
                if r>=256:best=max(best,delta)
            self.assertEqual(self.upper[m],best)
