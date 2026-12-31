from base6 import *
from zipfile import ZipFile
import re
D=W6/'docs'
d=D/'experiments/atg_tq6'
t=D/'experiments/results/atg_tq6'
def links(d,short=False):
 q=d/'results/atg_tq6'
 x=d/'atg_tq6'
 for p in list(q.glob('*.md'))+list(x.glob('*.md')):
    for a in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        rel=a.split('#')[0]
        assert (p.parent/rel).is_file(),(p,rel)
for p in list(d.iterdir())+list(t.iterdir()):
 txt=p.read_text()
 assert not any(m in txt for m in ('/home/','/mnt/','token=','PRIVATE KEY','http://','https://','/tmp/')), p
 assert all(l.rstrip()==l for l in txt.splitlines()),p
links(D/'experiments')
v=load('version.json')
assert sha(D/'external_inputs/TQ6.md')==v['goal']
with ZipFile(W6.parent/'TQ6-source.zip')as s,ZipFile(W6.parent/'TQ6-HHI.zip')as h:
 assert not s.testzip()and not h.testzip()
 assert set('HHI/'+k for k in s.namelist())=={k for k in h.namelist()if k.startswith('HHI/source/')}
 for n in s.namelist():
    assert s.read(n)==h.read('HHI/'+n)==(F/'publish/HHI'/n).read_bytes()
 for a in v['archives']:
    assert sha(W6.parent/a['name'])==a['sha256']
print('Links, zip integrity, equal source trees, input digest, docs namespace passed.')
