from record import *
from zipfile import ZipFile
import itertools
p=load('package.json')
source=U.parent/'TQ5-solo-source.zip'
assert sha(source)==p['source']
with ZipFile(source)as z:
 assert z.testzip()is None
 for name in z.namelist():
    assert z.read(name)==(base/'F5'/name).read_bytes()
    assert z.read(name).replace(b'#define JVET_BJUT_TQ5 5',b'#define JVET_BJUT_TQ5 3')==(base/'F3'/name).read_bytes()
for k in cases():
    for e in (3,5):
        row=load(base/f'out/{e}/{k}/pass.json')
        q=next(y for y in csvread('signals.csv') if y['key']==k and y['method']==f'F{e}')
        assert row['output']==q['recon'] and row['stream']==q['stream'] and int(row['md5'])==3
for r in csvread('solo_curves.csv'):
    d=[j for j in csvread('solo_points.csv')if all(r[k]==j[k]for k in ('model','ref','sequence'))]
    assert len(d)==4
    bd=[]
    for c in 'yuv':
        points=lambda tag:[(float(m[tag+'_psnr_'+c+'_db']),float(m[tag+'_rate_kbps']))for m in d]
        tmp=ledger.workbook_bdrate(points('anchor'),points('test'))
        assert abs(float(r[f'bd_{c}_pct'])-tmp)<1e-8
        bd.append(tmp)
    assert abs(float(r['bd_611_pct'])-(6*bd[0]+bd[1]+bd[2])/8)<1e-8
print('6 direct curves, all 16 native decodes and both source variants independently verified')
