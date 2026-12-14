from fractions import Fraction
import unittest

from ts_r125_neighbour import ARMS,TRAIN,counts,distribution,histogram,mass,project,table


class Neighbours(unittest.TestCase):
    def setUp(self):
        self.fair=counts({n:(None,None,{}) for n in TRAIN})
        self.bins=[[512,512],[11,7],[7,11],[21,19],[33,41],[78,36]]

    def test_neutral_group(self):
        expected=list(range(512))
        for a in ARMS:
            for band in table(self.fair[:1],a)[0]:self.assertEqual(band,expected)

    def test_distributions(self):
        for arm in ARMS:
            for k in (1,2):
                for y in (0,1):
                    total=sum(Fraction(*distribution(self.bins,y,k,h,arm)) for h in range(k+1))
                    self.assertEqual(total,1)
        for h in (0,1):
            self.assertEqual(mass(self.bins,1,h,'joint'),mass(self.bins,1,h,'split'))

    def test_binomial_equivalence(self):
        g=[[512,512],[4,3],[3,4],[16,9],[24,24],[9,16]]
        for k in (1,2):
            for h in range(k+1):
                self.assertEqual(len({Fraction(*mass(g,k,h,a)) for a in ARMS}),1)
        for j in range(512):
            seq=[project(mass(g,2,h,'shared'),j) for h in (0,1,2)]
            self.assertEqual(sorted(seq),seq)

    def test_joint_chroma_and_borders(self):
        # A preceding joint CbCr payload resides in Cb. Cr can also be separate.
        e=[0,2,0,12,6,4,4,4,16,16,3,2,4,4,8,16,2,1,4,1,25,1,25,0]
        self.assertEqual(histogram(' '.join(map(str,e)),None)[12,5,25],[0,1])
        e[14]=2
        with self.assertRaises(ValueError):histogram(' '.join(map(str,e)),None)
        e[14]=8;e[4]=e[10]=0;e[12]=2
        with self.assertRaises(ValueError):histogram(' '.join(map(str,e)),None)


if __name__=='__main__':unittest.main()
