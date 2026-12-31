from verify6 import *
from build6 import fullsource,score
def structure():
 a=[]
 for base in (proj,root/'plain',root/'off'):
  src0='#include "Contexts.h"\n#include "Picture.h"\n#include "../DecoderLib/BinDecoder.h"\n'
  e=['Picture','BinDecoder_Std']+(['e10::State','e10::Memory','e10::View','e10::TemporalPair','e10::Evidence']if base.name!='off'else[])+(['e10::Map6']if base.name=='HHI'else[])
  src0+='\n'.join(f'unsigned size{idx}(){{return sizeof({v});}}' for idx,v in enumerate(e))
  out=subprocess.check_output(['g++',*flags('CommonLib',base),'-S','-x','c++','-','-o','-'],input=src0,text=True)
  t=re.findall(r'movl\s+\$(\d+), %eax',out);assert len(t)>=len(e)
  for k,v in zip(e,t):a.append(dict(build=base.name,unit=k,bytes=v))
 write(tables/'structure.csv',a)
def testprofile(i):
 groups=banks(i);nd=0;fields0=set();ar=[];tr=[];uses=[];init=ix(read('dictionary'),'field')
 seen=0
 for j,group in enumerate(groups):
  keys=set();entries=group['tables'];counts=cc.Counter()
  assert len(entries)==(30 if j==0 else 26)
  for k,q in enumerate(entries):
   assert len(q['tests'])==6 and len(q['weights'])==64 and 0<=min(q['weights'])<=max(q['weights'])<=15
   for f,level in q['tests']:
    v=init[str(f),];assert enabled(i,v)
    counts[v['source6']]+=1;keys.add((f,level))
    uses.append((f,level))
  hit={f for f,v in keys};fields0|=hit;nd+=len(keys)
  for k in range(5):
   if counts[letters[k]]:seen|=1<<k
  r=rd(root/'work'/f'{i}_{j}/ok.json')
  assert sha(bankname(i,j))==r['row']['model']
  tr.append(r['row'])
  ar.append(dict(mode=i,method=name(i),bank=j,units=len(entries),fields=len(hit),distinct=len(keys),bias=group['bias'],**{c:counts[c]for c in 'B'+letters}))
 assert seen==mask(i),(i,seen,mask(i))
 a=mask(i)
 info=dict(mode=i,method=name(i),scope=sym(a),mask=a,teacher='restricted'if i>=100 else'common',label_bits=width(i),grid=bool(a&4),texture=bool(a&8),motion=bool(a&8),history=bool(a&16),edges=bool(a&3),sps=hex(version(i)),tables=56,weight_B=1792,odds_B=388,model_B=2180,state_B=576,fields=len(fields0),distinct=nd,score=hashlib.sha256(score(i).encode()).hexdigest(),published=int(i in chosen))
 counts=cc.Counter(uses)
 fs=[dict(mode=i,method=name(i),field=f,branch=init[str(f),]['source6'],tests=sum(n for (j,v),n in counts.items()if j==f),cuts=sum(j==f for j,v in counts)) for f in sorted(fields0)]
 return info,ar,tr,fs
def catalog():
 all0=[testprofile(i)for i in selected()]
 for k,fn in enumerate(['models','banks','development','field_use']):write(tables/(fn+'.csv'),[x[0]for x in all0] if k==0 else sum((x[k]for x in all0),[]))
 out=[]
 for i in range(100,132):
  if i not in selected():continue
  for g in (0,1):
   a=rd(meta/f't-{i}-{g}.json');assert a['teacher']==sha(models/('teacher'+key(i,g)))and a['thresholds']==sha(tables/f'splitsi{i}_{g}.csv')
   assert a['fields']==sum(int(enabled(i,q))for q in fields)
   out.append(a)
 write(tables/'teacher.csv',out)
def programs():
 a=[];c=[];expected=ix(read('release'),'mode')
 for i in [-2,-1,0]+selected():
  f=app(i);digest=sha(f)
  if i in chosen:
   rec=expected[str(i),];assert digest==rec['DecoderApp']
   pkg=pub/rec['package'];assert sha(pkg)==rec['source']
   with zipfile.ZipFile(pkg)as z:
    assert len(z.namelist())==373 and not z.testzip()
    for k,v in fullsource(i).items():
     data=v if isinstance(v,bytes)else v.read_bytes()
     assert z.read(k)==data,k
     original=src.parent/k
     if original.read_bytes()!=data:c.append(dict(mode=i,method=name(i),path=k,size=len(data),sha=hashlib.sha256(data).hexdigest(),reference=sha(original)))
  elif i>0:
   rec=rd(prog(i).parent/'DecoderApp.json')
   assert rec['sha']==digest and rec['model']==hashlib.sha256(score(i).encode()).hexdigest()
  elif i==-1:assert digest==rd(v5/'metadata/38P.json')['DecoderApp']
  text,data,bss=map(int,subprocess.check_output(['size',f]).decode().splitlines()[1].split()[:3])
  sym0=subprocess.check_output(['nm','-S','-C',f]).decode()
  def symbol(key0):return sum(int(r.split()[1],16)for r in sym0.splitlines() if key0 in r)
  score0=symbol(' T e10::State::additive(');odds=symbol('::oddsRatio')
  lut=symbol('::v5table');grid0=symbol(' T e10::capture(CodingUnit const&)')
  if i>0:
   assert score0 and odds==388 and lut==1792,(i,score0,odds,lut)
   assert bool(grid0)==bool(width(i)),(i,grid0,width(i))
  a.append(dict(mode=i,method=name(i),sha=digest,bytes=f.stat().st_size,text=text,data=data,bss=bss,scorer_text=score0,weights=lut,odds=odds,capture_text=grid0))
 write(tables/'binaries.csv',a);write(tables/'changes.csv',c)
 write(tables/'refstreams.csv',[dict(case=k,stream=t['stream'],bits=t['bits'],source=t['reference'])for (k,),t in frozen0.items()])
def evidence():
 a=ix(read('points'),'case','mode');assert len(a)==800
 for k in ev:
  assert a[k,'31']['bits']==frozen0[k,]['bits']
  for i in selected():assert sha(stream(i,k))==a[k,str(i)]['stream']
 v=ix(read('hold_points'),'case','mode')
 assert len(read('held_decode'))==len(v)==208
 for t in read('held_decode'):
  assert t['stream']==v[t['case'],t['mode']]['stream']and t['frames']==v[t['case'],t['mode']]['frames']and t['binary']==sha(app(int(t['mode'])))
 assert len(read('native'))==18 and len(read('native_release'))==8
 for t in read('native'):
  k=t['cfg'];i=int(t['mode']);f=root/'tests'/k/f'g{i}'
  assert sha(f/'enc.yuv')==sha(f/'dec.yuv')==t['recon']and sha(f/'v.bin')==t['stream']
  if i:assert sha(stream(i,'crop'+k))==t['stream']
  if k=='RA':assert (f/'cra.yuv').read_bytes()==(f/'enc.yuv').read_bytes()[32*128*128*3:]
  elif i:assert sha(f/'analyser.yuv')==t['recon']
 for t in read('native_release'):
  f=root/'testprod'/t['mode'];assert sha(f/'enc.yuv')==sha(f/'LB.yuv')==sha(f/'analysis.yuv')==t['lb']
  assert sha(f/'RA.yuv')==t['ra']and sha(f/'cra.yuv')==t['cra']
 assert len(read('recon'))==52 and len(read('reject'))==11
 log('verified',len(a),len(v))
if __name__=='__main__':
 if 'setup'in sys.argv:structure()
 else:catalog();programs();evidence()

