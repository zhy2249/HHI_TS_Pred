"""Deterministic native fixtures from archived signed q plus artificial range and geometry cases."""
import argparse
import gzip
import json
import random
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('corpus', type=Path)
parser.add_argument('--components', action='store_true', help='add active U and V fixtures for each geometry')
parser.add_argument('--cu-kinds', action='store_true', help='append signaled inter, intra, IBC and palette routing fixtures')
args = parser.parse_args()
for name in ('BQMall', 'FourPeople', 'PartyScene', 'Johnny'):
    path = args.corpus / f'{name}_QP22__R13-1' / 'corpus.jsonl.gz'
    with gzip.open(path, 'rt') as records:
        count = 0
        for line in records:
            v = json.loads(line)
            if v['kind'] != 'tu':
                continue
            assert v['native_verified'] and v['range'] == 15 and max(v['w'],v['h']) <= 32
            print(v['w'],v['h'],v['component'],v['qp'],v['rice'],0,0,1,
                  int(v['is_intra_cu']),int(v['slice_type']=='I'),*v['q'])
            count += 1
            if count == 32:
                break
        assert count == 32

rng = random.Random(20261208)
for w in (2,4,8,16,32):
    for h in (2,4,8,16,32):
        for index,(bd,off,ts) in enumerate(((0,0,1),(1,0,1),(2,0,1),(0,1,1),(0,0,0))):
            levels = [rng.choice((0,0,-1,1,2,-3,7,10,-11,51,-32768,32767)) for _ in range(w*h)]
            levels[0] = -32768
            print(w,h,index%3,27,1+(index%4),bd,off,ts,1,1,*levels)

# Append these blocks after v3's fixtures to preserve the exact original prefix.
if args.components:
    for w in (2,4,8,16,32):
        for h in (2,4,8,16,32):
            for comp in (1,2):
                levels = [rng.choice((0,0,-1,1,2,-3,7,10,-11,51,-32768,32767)) for _ in range(w*h)]
                levels[0] = -32768
                print(w,h,comp,27,2,0,0,1,1,1,*levels)

if args.cu_kinds:
    for w,h in ((4,8), (8,8)):
        for comp in (0,1,2):
            for cu_mode in range(4):
                # The same input across modes isolates the CU gate. Palette is a
                # routing-only fixture since a palette CU carries no TS residual.
                levels = ([4,1,0,-2,3,1,-1,0] * (w*h//8))
                print(w,h,comp,27,1,0,0,1,cu_mode,0,*levels)
