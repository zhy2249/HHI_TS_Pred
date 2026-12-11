import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from batch_test import _observation_identity, _r19_encoder_matches
from ts_r19.full import FRAMES, QPS, ROLES
from ts_r19.full_results import ACTIVE, collect, from_native, hashes, paired


class DeliveryTest(unittest.TestCase):
    def test_anchor_identity_and_role_override(self):
        with patch.dict(os.environ,{},clear=True):
            baseline=_observation_identity('current')
            self.assertNotIn('TS_R19_MASK',baseline)
            with patch.dict(os.environ,{'TS_R19_MASK':'5','TS_R19_SHADOW':'0','TS_R19_STATS':'0'}):
                self.assertNotEqual(baseline,_observation_identity('current'))
                self.assertTrue(_r19_encoder_matches(ACTIVE))
                self.assertFalse(_r19_encoder_matches(ACTIVE.replace('role=apply','role=shadow')))
                self.assertFalse(_r19_encoder_matches('EXPERIMENT: TS_FIXED_PREDICTOR=current'))
                with patch.dict(os.environ,{'TS_R19_MASK':'4'}):
                    self.assertFalse(_r19_encoder_matches(ACTIVE))

    def test_poc_coverage_and_repetition(self):
        h=','.join(['0'*32]*3)
        e=''.join(f'POC {p} X B-SLICE [MD5:{h}]\n' for p in (0,1))
        d=e.replace(']',',(OK)]')
        hashes(e+10*d,2,10)
        for text in (e+9*d,e+10*d.replace(h,'f'+h[1:]),e+d.replace('POC 1','POC 0')):
            with self.assertRaises(ValueError):hashes(text,2,10)

    def test_paired_curves_and_missing_point(self):
        rows={}
        for role in ROLES:
            for name,n in FRAMES.items():
                for i,q in enumerate(QPS):
                    rows[role,name,q]={'status':'measured','rate_kbps':(1000/(i+1))*(.98 if role=='R19' else 1),
                                      'psnr_y_db':40-2*i,'psnr_u_db':42-2*i,'psnr_v_db':43-2*i,
                                      'enc_cpu_s':100+(5 if role=='R19' else 0),'dec_cpu_s':2}
        curves,replaced=paired(rows)
        self.assertEqual(len(curves),8)
        self.assertEqual(len(replaced),28)
        for r in curves:
            for field in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct'):
                self.assertAlmostEqual(r[field],-2,places=8)
            self.assertEqual(r['enc_cpu_s_ratio_pct'],105)
        rows['R19','BQMall',27]={'status':'missing'}
        curves,replaced=paired(rows)
        self.assertEqual(len(curves),7)
        self.assertEqual(next(r for r in curves if r['sequence']=='BQMall')['bd_611_pct'],'')
        self.assertEqual(next(r for r in replaced if r['sequence']=='BQMall' and r['qp']==27)['bd_611_pct'],'')
        self.assertIsInstance(next(r for r in replaced if r['sequence']=='BQMall' and r['qp']==32)['bd_611_pct'],float)

    def test_native_reader_uses_actual_role_and_full_length(self):
        h=','.join(['0'*32]*3)
        e=''.join(f'POC {p} X B-SLICE [MD5:{h}]\n' for p in range(2))
        d=e.replace(']',',(OK)]')
        header='EXPERIMENT: TS_FIXED_PREDICTOR=current; syntax=experimental-v1\n'
        metrics='Total Frames Y-PSNR U-PSNR V-PSNR\n2 a 10.12 35.1 36.2 37.3\n Total Time: 2.1 sec. [user] 2.3 sec. [elapsed]\n'
        with TemporaryDirectory() as tmp,patch.dict(FRAMES,{'fixture':2}):
            path=Path(tmp)/'combined.log';bit=Path(tmp)/'stream.bin';bit.write_bytes(b'fixture')
            path.write_text(header+ACTIVE+'\n'+e+metrics+10*(d+' Total Time: 0.1 sec.\n'),encoding='utf-8')
            r=from_native('R19','fixture',32,path,path,bit,10)
            self.assertEqual(r['frames'],2)
            self.assertAlmostEqual(r['dec_cpu_s'],.1)
            with self.assertRaises(ValueError):from_native('Current','fixture',32,path,path,bit,10)
            with patch.dict(FRAMES,{'fixture':3}),self.assertRaises(ValueError):
                from_native('R19','fixture',32,path,path,bit,10)


if __name__=='__main__':
    unittest.main()
