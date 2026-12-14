from pathlib import Path
import subprocess
import tempfile
import unittest

from ts_r127_rank import ARMS,PRICE,ROOT,TRAIN,parse,target,train


# A new group begins with a negative level of magnitude two. Its next
# copy transmits rank one, so the next neighbour is -1 until inversion.
SAMPLE=[
    (0,0,0,0,2,2, 0,0, 0,0,-2,2,0,1,0,0,80,1,80,0),
    (1,2,1,0,2,2,-2,0,-2,0,-2,1,2,1,0,5,80,0,80,0),
    (2,5,2,0,2,2,-1,0,-2,0, 1,2,2,0,0,6,80,1,80,0),
    (0,0,0,0,2,2, 0,0, 0,0, 1,1,0,0,0,0,80,0,80,0),
    (1,1,0,1,2,2, 0,1, 0,1,-1,1,0,1,0,2,80,0,80,0),
    (2,2,1,0,2,2, 1,0, 1,0, 1,1,0,0,0,1,80,0,80,0),
    (3,4,1,1,2,2,-1,1,-1,1, 4,4,0,0,0,0,80,1,80,0),
]


def stream(data):
    return ''.join(' '.join(map(str,row))+'\n' for row in data)


class SignProbe(unittest.TestCase):
    def test_interior(self):
        h=parse(stream(SAMPLE),None)
        self.assertEqual(sum(n+z for n,z in h.values()),len(SAMPLE))
        self.assertEqual(h[0,7,80],[0,1])
        self.assertEqual(h[0,6,80],[1,0])
        m=train({name:(None,None,h) for name in TRAIN})
        self.assertLess(target(m,'large',0,5,80),80)
        self.assertGreater(target(m,'large',0,6,80),80)
        self.assertEqual(target(m,'small',0,6,80),80)

    def test_reject_final_magnitude_in_prepass(self):
        for col,v in ((6,-2),(8,-1),(10,-1),(11,1),(12,0),(13,1),(15,5)):
            modified=[list(s) for s in SAMPLE]
            modified[2][col]=v
            with self.assertRaises(ValueError):parse(stream(modified),None)

    def test_lean(self):
        h=parse(stream(SAMPLE),None)
        m=train({name:(None,None,h) for name in TRAIN})
        fees=[0,0,0]
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'signed'
            with path.open('x') as fp:
                for a,b in PRICE:print(0,a,b,file=fp)
                for a,b in m:print(1,a,b,file=fp)
                for _ in TRAIN:
                    print(2,1,file=fp)
                    for e in SAMPLE:
                        s=e[12];j,gt=e[-4:-2]
                        q=target(m,ARMS[s],0,e[15],j)
                        fees[s]+=PRICE[q][gt]-PRICE[j][gt]
                        print(3,*e[:-2],q,file=fp)
            status=subprocess.check_output(['lake','env','lean','--run','CheckSignedRank.lean',str(path)],
                                           text=True,cwd=ROOT/'lean').strip()
        self.assertEqual(status,'events=14 oriented=8 charges='+' '.join(map(str,fees)))


if __name__=='__main__':unittest.main()
