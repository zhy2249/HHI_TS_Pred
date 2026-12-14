"""Profile-log regression checks only. No video, applications or job launches."""
from pathlib import Path
import tempfile
import unittest

from ts_r85_point import require_profile


def log(side,version,marker=True):
    result=[]
    if marker:result.append(f'TS {side} profile=R{version} selection=TypeDef.h mask=7')
    if version==142:
        for tag in (85,86,87,89,92,100,102,109,114,122,123,126,131,136,142):
            result.append(f'TS R{tag} {side} compiled=1 enabled={int(tag!=102)}')
    else:result.append(f'TS R142 {side} compiled=0 enabled=0')
    result.append(f'TS R82 {side} compiled=1 enabled=1 mask=7')
    return '\n'.join(result)+'\n'


class Profile(unittest.TestCase):
    def validate(self,enc,dec,expected):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'encode.log').write_text(enc)
            (d/'decode.log').write_text(dec)
            require_profile(d,'RA',expected)

    def test_fixed(self):
        for v in (82,142):self.validate(log('encoder',v),log('decoder',v),v)

    def test_wrong_profile(self):
        with self.assertRaises(ValueError):
            self.validate(log('encoder',142),log('decoder',82),142)
        with self.assertRaises(ValueError):
            self.validate(log('encoder',82),log('decoder',82),142)

    def test_wrong_mask_or_missing_identity(self):
        for dec in (log('decoder',142).replace('mask=7','mask=0'),log('decoder',142,False)):
            with self.assertRaises(ValueError):self.validate(log('encoder',142),dec,142)

    def test_historical_ra(self):
        self.validate(log('encoder',142,False),log('decoder',142,False),142)
