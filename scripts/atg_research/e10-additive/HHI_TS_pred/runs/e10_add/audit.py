import sys,zipfile,re,csv,json,hashlib,itertools
from pathlib import Path as P
def H(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
z,prev,anchor=sys.argv[1:]
assert H(z)=='166101f736459d768cde2f65c6cdc12303e211db7e584bece967824d93904941'
assert H(prev)=='04d90d39b5d6b6775bc0309fc4753a6e0148f0cbf8d38a47f90e96cbd93cd7eb'
assert H(anchor)=='e2fdb49ae52aca75b1f9973ef2ff2758db78ad2bc65959243887a55dd9986f36'
with zipfile.ZipFile(z)as f,zipfile.ZipFile(prev)as old,zipfile.ZipFile(anchor)as cur:
 assert f.namelist()==old.namelist() and not f.testzip()
 files=[n for n in f.namelist()if not n.endswith('/')]
 assert sorted(files)==sorted('source/'+n.split('/',1)[1] for n in cur.namelist()if not n.endswith('/'))
 assert len(set(files))==len(files)==323
 print('SHA-256',H(z),'files',len(files))
 print('changed from light',*[n for n in files if f.read(n)!=old.read(n)])
 for d in ['release','g0','g1','g2']:
  names=sorted(str(p.relative_to(d))for p in P(d,'source').rglob('*')if p.is_file())
  assert names==sorted(files)
  for p in names:
   b=f.read(p)
   if p.endswith('/TypeDef.h') and d!='release':
    b=b.replace(b'#define JVET_BJUT_ATG_E10 3\n',b'#define JVET_BJUT_ATG_E10 '+d[-1].encode()+b'\n')
   assert (P(d)/p).read_bytes()==b,(d,p)
  print('match tree',d)
 k='source/Lib/CommonLib/Contexts.cpp'
 orig=old.read(k).decode();src=f.read(k).decode()
 assert orig.split('#elif JVET_BJUT_ATG_E10 == 3')[0]==src.split('#elif JVET_BJUT_ATG_E10 == 3')[0]
 print('contexts',len(orig.splitlines()),len(src.splitlines()))
 h='source/Lib/CommonLib/Contexts.h'
 assert old.read(h).split(b'#else\nnamespace e10 {\nstruct Point{')[0]==f.read(h).split(b'#else\nnamespace e10 {\ninline unsigned bits(')[0]
j3=src.split('#elif JVET_BJUT_ATG_E10 == 3')[1]
assert all(x not in j3 for x in ('advance(', 'status=', 'requestDeep', 'matrix[', 'struct Rule'))
get=lambda file:list(csv.DictReader(open(file)))
seq=[v['case'] for v in get('cases.csv') if v['scope'] in ('dev32','history','unseen32')]
assert len(seq)==28
def parse(s):
 return [list(map(int,row.split(','))) for row in re.findall(r'\{([,\d-]+)\}',j3.split(s,1)[1].split('};',1)[0])]
wide=parse('fullScore[][64] = {'); small=parse('joint[][32] = {')
assert (len(wide),len(small))==(62,292)
floats=[int(q)for q in open('frozen/dense/direct').read().split()];cut,*limits=map(int,open('frozen/dense/short').read().split())
cases=re.split(r'  case (\d+):\n',j3)[1:]
cases=dict(zip(map(int,cases[::2]),cases[1::2]))
audit=[];u=v=0
for g in range(20):
 model=P(f'frozen/dense/{g}.add').read_text().splitlines()
 L=int(model[0].split()[0]);assert len(model)==L*2+1
 if g not in cases:assert not L
 part=cases.get(g,'')
 actual=[q for q in part.splitlines() if ' += fullScore[' in q or ' += weight<' in q]
 assert len(actual)==L and all(len(re.findall('<<[1-5]',q))==5 for q in actual)
 assert all(not re.search(r'\bd[0-3]\b',q.split('+=')[1])for q in actual)
 if limits[g]<L:
  assert part.count('if (shortPath)')==1
  assert sum(' += fullScore[' in q or ' += weight<' in q for q in part.split('if (shortPath)')[0].splitlines())==limits[g]
 bias=0;shortbias=0
 for i,q in enumerate(actual):
  b=list(map(int,model[2+2*i].split()));assert len(b)==64
  if g in floats:
   assert f'fullScore[{u}]'in q and wide[u]==b
   u+=1
  else:
   shift,idx=map(int,re.search(r'weight<(\d+)>\((\d+),',q).groups())
   assert v==idx and len(small[v])==32
   assert all(((small[v][k&31]>>((k>>5)*4))&15)*shift+min(b)==b[k] for k in range(64))
   bias+=min(b)
   if i<limits[g]:shortbias+=min(b)
   v+=1
 if L:
  assert int(re.search(r'int d0 = (-?\d+)',part)[1])==shortbias
  assert sum(map(int,re.findall(r'd0 \+= (-?\d+);',part)))+shortbias==bias
 rows=[q for x in seq for q in get(P('frozen/priced',x,'families.csv'))if int(q['syntax'])==g]
 count=sum(int(q['events'])for q in rows)
 pred=sum(int(q['conditions'])for q in rows)
 assert pred%6==0
 reads=pred//6
 assert limits[g]*count<=reads<=L*count
 audit.append(dict(family=g,full=L,short=limits[g],stored_bits=8 if g in floats else 4,events=count,active=count if L else 0,conditions=pred,reads=reads))
assert (u,v)==(62,292)
with open('cert/activity.csv','w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]),lineterminator='\n');w.writeheader();w.writerows(audit)
total=lambda k:sum(q[k]for q in audit)
n=total('events')
print('exact weights',64*(u+v),'tables',u,v,'events',n,'active',total('active'),'reads',total('reads'),'average',total('reads')/n,'tests',total('conditions')/n)
print('worst-case width',max(row['full']for row in audit),'non-serial')
