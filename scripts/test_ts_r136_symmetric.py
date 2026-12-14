import unittest
from ts_r136_symmetric import U,equivalent,odds,project
from ts_r122_shift import predict


class Tilt(unittest.TestCase):
    def test_full_rows(self):
        for j in range(512):
            self.assertEqual(project(j,0),j)
            for d in (-U,-1,0,1,U):
                a,b=odds(j,d)
                self.assertEqual(odds(511-j,-d),(b,a))
                self.assertIn(project(j,d),range(512))

    def test_domain(self):
        for d in (-U-1,U+1):
            with self.assertRaises(ValueError):equivalent(d)
            with self.assertRaises(ValueError):project(11,d)

    def test_replay_adapter(self):
        for d in (-U,0,U,-2976687,2011724):
            s=equivalent(d)
            self.assertTrue(all(project(j,d)==predict(j,s,1) for j in range(512)))
