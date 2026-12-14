"""Check the delivery's class inclusion independently of the video data."""
import unittest

from ts_r142_summary import groups
from ts_target_scope import validate_roster


def row(kind,name,rate=-0.2,complete=1):
    return dict(configuration=kind,sequence=name,complete_windows=complete,Y=rate,U=rate,V=rate,weighted=rate)


class ShortTables(unittest.TestCase):
    def test_partial_and_d(self):
        data=[row('RA',s) for s,g in validate_roster('RA').items() if g=='C']
        data.extend([row('RA','Cactus',-99,0),row('RA','BQSquare',-99),row('LB','RaceHorses',-99)])
        out={(q['mode'],q['classes']):q for q in groups(data)}
        self.assertEqual(out['RA','C']['weighted'],-0.2)
        self.assertEqual(out['RA','ABC']['complete'],4)
        self.assertEqual(out['RA','ABC']['weighted'],'')
        self.assertEqual(out['LB','BCE']['weighted'],'')
        self.assertEqual(out['LB','BCE']['complete'],0)

    def test_sequence_weighting(self):
        rows=[row(mode,s,-1 if g=='C' else 0) for mode in ('RA','LB') for s,g in validate_roster(mode).items()]
        out={(r['mode'],r['classes']):r for r in groups(rows)}
        self.assertAlmostEqual(out['RA','ABC']['weighted'],-4/15)
        self.assertAlmostEqual(out['LB','BCE']['weighted'],-4/12)
        self.assertAlmostEqual(out['LB','CE']['weighted'],-4/7)

    def test_duplicates_and_weight(self):
        data=[row('RA',s) for s,g in validate_roster('RA').items() if g=='C']
        with self.assertRaises(ValueError):groups(data+data[:1])
        data[-1]['weighted']=0
        with self.assertRaises(ValueError):groups(data)
