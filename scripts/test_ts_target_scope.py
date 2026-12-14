"""Scope regression tests. No codec invocation or video access."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from fractions import Fraction

from ts_target_scope import GROUPS,role,eligible,validate_roster
from ts_panel_gap import panel,summary,mean,join_ra
from ts_r20_results import write_csv
from ts_r89_bridge import curves
from ts_r85_point import params


class ScopeTest(unittest.TestCase):
    def test_official_and_local(self):
        self.assertEqual(len(validate_roster('RA')),15)
        self.assertEqual(len(validate_roster('LB')),12)
        for name,group in GROUPS.items():
            self.assertEqual(eligible('RA',name),group in 'ABC')
            self.assertEqual(eligible('LB',name),group in 'BCE')
            if group=='D':
                for k in ('LB','RA'):
                    self.assertEqual(role(k,name),'reference_only')
            if group=='A':
                self.assertEqual(role('RA',name),'final_only')
        self.assertEqual(role('RA','Cactus'),'supplementary')
        self.assertEqual(role('RA','PartyScene'),'primary')
        self.assertEqual(role('LB','FourPeople'),'primary')
        self.assertEqual(role('LB','Cactus'),'supplementary')

    def test_short_duration_guard(self):
        for name,cfg,n in [('PartyScene','RA',32),('Cactus','RA',64),('BQMall','LB',33),
                           ('Cactus','LB',65),('FourPeople','RA',33),('PartyScene','RA',500)]:
            with self.assertRaises(ValueError):
                params(name,cfg,n,0,32,Path('/not-read'))

    def test_B_class_preset(self):
        with patch.object(Path,'stat') as stat,patch('ts_r85_point.sha',return_value='placeholder'):
            stat.return_value.st_size=10**11
            _,flags,_=params('Cactus','RA',33,96,37,Path('/test'))
        self.assertIn('--IntraPeriod=64',flags)
        self.assertTrue(any(x.endswith('classB_randomaccess.cfg') for x in flags))

    @staticmethod
    def fake(seq,start,rate,n=33):
        return [dict(sequence=seq,start=start,frames=n,qp=qp,Current=b,R109=b*rate,
                     Y=q,U=q+1,V=q+2) for qp,b,q in ((22,1000,40),(27,500,36),(32,230,33),(37,110,30))]

    def test_complete_D_cannot_change_primary(self):
        group=self.fake('BQMall',256,0.99)
        diagnostic=self.fake('BlowingBubbles',256,0.5)
        unrelated=self.fake('BQMall',288,0.9)[:2]+self.fake('BQMall',320,0.9)[2:]
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)
            for i,data in enumerate([group,group+diagnostic+unrelated,diagnostic]):
                root=d/str(i)
                root.mkdir()
                write_csv(root/'knots.csv',data)
                write_csv(root/'curves.csv',list(curves(data,[],('R109',))))
                (root/'identity.json').write_text('{}')
                roster,values,_,excluded=panel(root,'RA','R109',33)
                self.assertEqual(len(roster),15)
                self.assertFalse(any(x['group']=='D' for x in roster))
                self.assertEqual(len(excluded),0 if i==0 else 4)
                if i==2:self.assertIsNone(mean(values))
                else:
                    self.assertEqual(len(values),1)
                    self.assertAlmostEqual(float(mean(values)),-1)
                self.assertIsNone(summary('RA',values)['ABC']['complete_mean_pct'])

    def test_disjoint_supplement(self):
        with tempfile.TemporaryDirectory() as temp:
            a=Path(temp)/'C';b=Path(temp)/'B'
            for dst,data in ((a,self.fake('BQMall',256,0.99)),
                             (b,self.fake('Cactus',96,0.91)[:1]+self.fake('BlowingBubbles',0,0.5))):
                dst.mkdir()
                write_csv(dst/'knots.csv',data)
                write_csv(dst/'curves.csv',list(curves(data,[],('R109',))))
                (dst/'identity.json').write_text('{}')
            rows,values,sources,excluded=join_ra(a,[b],'R109',33)
            self.assertEqual((len(rows),len(values),len(sources),len(excluded)),(15,1,2,4))
            self.assertAlmostEqual(float(mean(values)),-1)
            self.assertEqual(next(x['weighted'] for x in rows if x['sequence']=='Cactus'),'')
            with self.assertRaises(ValueError):join_ra(a,[a],'R109',33)

    def test_sequence_weights(self):
        v=lambda n:(Fraction(n),Fraction(n),Fraction(n))
        groups=[('A',v(0))]*6+[('B',v(-1))]*5+[('C',v(-2))]*4
        self.assertAlmostEqual(summary('RA',groups)['ABC']['complete_mean_pct'],-13/15)
        self.assertAlmostEqual(summary('RA',groups+[('D',v(-99))])['ABC']['complete_mean_pct'],-13/15)
        low=[('B',v(0))]*5+[('C',v(-1))]*4+[('E',v(-2))]*3
        self.assertAlmostEqual(summary('LB',low)['BCE']['complete_mean_pct'],-10/12)
        self.assertAlmostEqual(summary('LB',low)['CE']['complete_mean_pct'],-10/7)


if __name__=='__main__':unittest.main()
