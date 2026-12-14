import unittest
from ts_r141_regret import minimax,PRICE
from ts_r142_wire import check
from ts_r113_bet import blend


class BorderRegret(unittest.TestCase):
    def test_matching(self):
        # Q15 rounding can make another row cheaper at the very same
        # midpoint. Compare to the complete expected price enumeration.
        changes=[]
        for j in range(512):
            q,r,a,b=minimax(j,j)
            x=2*j+1
            costs=[(1024-x)*u+x*v for u,v in PRICE]
            self.assertEqual(costs[q],min(costs))
            self.assertEqual((r,a,b),(costs[q]-costs[j],0,0))
            if q!=j:
                self.assertLess(r,0)
                changes.append((j,q,r))
        self.assertEqual(len(changes),48)
        self.assertIn((236,237,-379),changes)

    def test_interval(self):
        for a,b in [(511,0),(453,244),(340,258),(121,17)]:
            q,r,x,y=minimax(a,b)
            def risk(k,u):
                fee=lambda i:(1024-u)*PRICE[i][0]+u*PRICE[i][1]
                return fee(k)-min(fee(a),fee(b))
            self.assertLessEqual(r,min(x,y))
            for u in range(2*b+1,2*a+2,9):
                self.assertLessEqual(risk(q,u),r)
            self.assertEqual(max(risk(q,u) for u in (2*b+1,2*a+1)),r)

    def test_no_trial_inspects_first_score(self):
        # A k=1 update followed by a bypass k=0 in the same picture.
        j=244;b=170;c=208
        q=blend(j,b,0)
        change=PRICE[j][0]-PRICE[b][0]
        first=f"0 26 1 1 2 2 1 0 1 {j} 1 {b} {c} 0 {change} 0 {q} {PRICE[q][0]-PRICE[j][0]}"
        second=f"0 25 1 1 2 2 0 0 0 {j} 0 {j} {j} {change} {change} 0 {j} 0"
        tab=[[(b,c)]*512]*2
        self.assertEqual(check(first+'\n'+second,tab,4)['events'],2)
        with self.assertRaises(ValueError):
            check(first+'\n'+second.replace(f' {change} {change} ', ' 0 0 '),tab,4)
