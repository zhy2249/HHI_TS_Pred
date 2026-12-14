import unittest
from ts_r142_crossed import ORDERS,bounds,pair_ratio,phase_samples


class Crossing(unittest.TestCase):
    def test_core_and_period(self):
        cases=[dict(wave=w,core=c,arm=arm,cpu=(c+1)*(w+1)*(1005 if arm=='candidate' else 1000),wall=1)
               for w,arms in enumerate(ORDERS) for c,arm in enumerate(arms)]
        self.assertAlmostEqual(pair_ratio(cases)['cpu_geometric_pct'],100.5)
        self.assertAlmostEqual(pair_ratio(cases)['cpu_total_pct'],125.625)
        self.assertEqual(bounds(cases,'cpu')[-3:],(100500000,100500001,1))
        cases[0]['arm']='control'
        with self.assertRaises(ValueError):pair_ratio(cases)

    def test_threshold_is_strict(self):
        self.assertEqual(bounds([dict(cpu=t) for t in (101,100,100,101)],'cpu')[-1],0)
        self.assertEqual(bounds([dict(cpu=t) for t in (101,100,100,100.999)],'cpu')[-1],1)

    def test_same_path_both_waves(self):
        s=[dict(mono=i) for i in range(10)]
        t=[dict(wave=w,launch_ns=i*10**9) for w,i in [(0,1),(0,2),(1,6),(1,7)]]
        self.assertEqual(phase_samples(s,t,0),s[1:6])
        self.assertEqual(phase_samples(s,t,1),s[6:])
