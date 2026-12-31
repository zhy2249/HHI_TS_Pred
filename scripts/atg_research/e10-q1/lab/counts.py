import os,csv,re,json,hashlib
from pathlib import Path as P
import numpy as np
from collections import Counter
from qbase import T,X,W,write,tables
w=W/'docs/experiments/results/atg_e10_mixed/ma1'; src=P(__file__).resolve().parents[1]/'HHI/source/Lib/CommonLib'
def rows(p):return list(csv.DictReader(P(p).open(encoding='utf-8-sig')))
F=[6,7,8,11,12,14,15,16,17,18,19]
fam=np.array(list(map(int,(X/'lab/family.h').read_text().split('={',1)[1].split('}')[0].split(','))),np.int16)
assert len(fam)==1362
syntax={}
for r in rows(w/'syntax.csv'):
 for j in range(int(r['first']),int(r['last'])+1):
  assert int(r['family'])==fam[j]
  syntax[j]=r['context']
assert len(syntax)==1362
own=np.array(list(map(int,(X/'metadata/3_families.txt').read_text().split())))
assert len(own)==354
s=(src/'E10Models.inl').read_text().split('unsigned State::additive(',1)[1].split('  default: return raw;',1)[0]
def field(s):
 a=set(map(int,re.findall(r'weight<\d+>\((\d+),',s)))
 b=set(map(int,re.findall(r'fullScore\[(\d+)\]\[',s)))
 return a|{292+i for i in b}
sets,counts,nbits={}, {}, {}
for m in re.finditer(r'^  case (\d+):([\s\S]*?)(?=^  case |\Z)',s,re.M):
 k=int(m[1]);z=m[2]
 sets[k]=field(z);counts[k]=(len(field(z.split('if (shortPath)')[0])),len(sets[k]))
assert 'useFrozen(mode,g)?'in (src/'Contexts.h').read_text().replace(' ','') and 'if(g==12)returnfalse;' in (src/'CommonDef.h').read_text().replace(' ','')
sets[12]=set();counts[12]=(0,0)
for g in F:
 assert sets[g]==set(np.where(own==g)[0].tolist())
 nbits[g]=sum(32 if t<292 else 64 for t in sets[g])
assert sum(nbits.values())==5952 and sum(len(sets[g]) for g in F)==150
use={(r['case'],int(r['atom'])):r for r in rows(X/'tables/usage.csv') if r['group']=='3'}
proof={r['case']:r for r in rows(T/'tables/proof.csv')}
ma={(r['cfg'],int(r['family'])):r for r in rows(w/'families.csv') if r['group']=='3'}
agg=[];familydata=[];ctxdat=[];raw0=np.zeros(1362);nobs=Counter()
for entry in rows(T/'tables/cases.csv'):
 if entry['window']!='main':continue
 k=entry['case'];cfg=entry['cfg'];r=X/'work'/k/'banks.dat';c=T.parent/'e10-ma1/traces/3'/(k+'.cmt')
 hashes=json.loads(c.with_suffix('.json').read_text())
 assert hashes['raw']==entry['source']==proof[k]['source']
 assert hashlib.sha256(r.read_bytes()).hexdigest()==proof[k]['banks']
 a=np.memmap(r,dtype='<u2',mode='r').reshape(-1,7)
 code=(a[:,0]&2047);idx=fam[code];y=(a[:,0]>>11)
 assert np.array_equal(a[:,6]>>8==20,np.isin(idx,F))
 assert np.array_equal(a[idx==12,1],a[idx==12,4])
 data=c.read_bytes();assert hashlib.sha256(data).hexdigest()==hashes['hash']
 assert data[:8]==b'CMTRACE1' and data[16]==3
 pos=33;i=0;num=0;loads=np.empty(len(a),dtype=np.uint8);word=np.empty(len(a),dtype=np.uint32)
 while pos<len(data):
  v=data[pos];pos+=1
  if v==254:assert pos+8==len(data);break
  if v==250:num+=1;continue
  if v==253:pos+=12;continue
  if v in (251,252):continue
  assert v<=32
  loads[i]=v;word[i]=data[pos]+256*data[pos+1]
  pos+=6+v*3;i+=1
 assert num==int(entry['frames']) and i==len(a)
 assert np.array_equal(a[:,1]+y*512,word)
 del data
 raw=a[:,1].astype(np.int32);new=a[:,4].astype(np.int32)
 logb=np.log2(np.where(y,2*new+1,1023-2*new)/np.where(y,2*raw+1,1023-2*raw))
 yq=use[k,20];mask=(a[:,6]>>8)==20
 assert [int(yq[t])for t in ['events','applied','changed','tables_read','peak']]==[int(mask.sum()),int(np.count_nonzero(loads[mask])),int(np.count_nonzero((new!=raw)&mask)),int(loads[mask].sum()),int(loads[mask].max())]
 t=entry['seq']
 agg.append(dict(k=k,cfg=cfg,seq=t,qp=int(entry['qp']),frames=num,n=i,q=int(mask.sum()),called=int(np.count_nonzero(loads[mask])),qreads=int(loads[mask].sum()),bits=int(entry['ref_bits'])))
 for g in F:
  valid=idx==g; l=loads[valid];tally=int(l.sum())
  assert set(np.unique(l)).issubset(set(counts[g]))
  row=dict(k=k,cfg=cfg,seq=t,qp=int(entry['qp']),f=g,n=len(l),call=int(np.count_nonzero(l)),loads=tally,changes=int(np.count_nonzero(raw[valid]!=new[valid])),gain=float(logb[valid].sum()),pct=float(logb[valid].sum()/int(entry['ref_bits'])*100),max=int(max(l,default=0)),min=int(min(l,default=0)))
  familydata.append(row)
 ct=np.bincount(code, minlength=1362);gain=np.bincount(code,weights=logb,minlength=1362);ll=np.bincount(code,weights=loads,minlength=1362)
 for j in list(np.where(ct>0)[0]):
  if fam[j] in F:ctxdat.append(dict(k=k,cfg=cfg,f=int(fam[j]),ctx=syntax[j],n=int(ct[j]),g=float(gain[j]),gp=float(gain[j]/int(entry['ref_bits'])*100),loads=int(ll[j])))
 del a
assert len(agg)==16
out=[]
for cfg in ['LB','RA']:
 cases=[r for r in agg if r['cfg']==cfg];assert len(cases)==8
 su=lambda k:sum(r[k]for r in cases)
 expected=next(r for r in rows(T/'supplement386/access.csv')if r['cfg']==cfg)
 assert su('n')==int(expected['regular']) and su('qreads')==int(expected['Q'])
 for g in F:
  group=[r for r in familydata if r['cfg']==cfg and r['f']==g];n=sum(r['n']for r in group);call=sum(r['call']for r in group);lk=sum(r['loads']for r in group)
  assert abs(call/su('n')*100-float(ma[cfg,g]['coverage_pct']))<1e-8
  assert abs(lk/su('n')-float(ma[cfg,g]['reads_per_bin']))<1e-8
  perseq=[sum(r['pct']for r in group if r['seq']==seq)/4 for seq in ('BQMall','Johnny')]
  part=[r for r in ctxdat if r['f']==g and r['cfg']==cfg]
  cc=[]
  for key in set(r['ctx']for r in part):
   xs=[r for r in part if r['ctx']==key]
   cc.append([key,sum(q['n'] for q in xs),sum(q['gp']for q in xs)/8])
  out.append(dict(f=g,cfg=cfg,size=nbits[g],lo=counts[g][0],hi=counts[g][1],n=n,call=call,pc=100*call/su('n'),obs=100*n/su('n'),perframe=call/su('frames'),changed=sum(r['changes'] for r in group),loads=lk,avg=lk/call if call else 0,share=100*lk/su('qreads'),lookup=lk/su('n'),gain=sum(perseq)/2,seq=perseq,above=sum(r['gain']>0 for r in group),wins=sum(r['n']>0 for r in group),bit=sum(r['gain']for r in group),old=float(ma[cfg,g]['solo_bd_611_pct']),context=sorted(cc,key=lambda t:-t[2])))
def export(out,agg,familydata):
 primary=[];ctx=[]
 for t in out:
  r=dict(t);ls=r.pop('context');z=r.pop('seq');r.pop('old')
  for k,n,p0 in ls:ctx.append(dict(cfg=r['cfg'],f=r['f'],ctx=k,events=n,nominal=p0))
  r.update(BQMall=z[0],Johnny=z[1]);primary.append(r)
 write(tables/'access.csv',primary);write(tables/'family_by_case.csv',familydata)
 write(tables/'totals.csv',agg);write(tables/'detail.csv',sorted(ctx,key=lambda r:(r['cfg'],r['f'],r['ctx'])))
export(out,agg,familydata)

