import shutil
from common import *
from pack import signal,payload,count
from lock2 import freeze
import concurrent.futures as cf
import time
q2=p/'e10-q2'
sys.path.insert(0,str(q2/'lab'))
from paths import origin0
sys.path.pop(0)
anchor=p/'e10-ma1/bin/Current/DecoderApp'
parent=q2/'HHI/bin/release/DecoderApp'
old=d5/'speed/build/DecoderD5'
observer=work/'SideObserver'
align=work/'align'
where=wk/'ctc';cash=where/'path2/work';binroot=cash/'bits';raw=where/'work/bvi'
ref={(r['case'],r['id']):r for r in read(q2/'tables/points.csv')if r['id'] in ('0','567')}
pop=read(d5/'tables/panel.csv');qual={z['case']:z for z in read(d5/'tables/quality.csv')}
cas={r['case']:r for r in pop if (r['cfg']=='LB' and 'LB7'in r['pools'].split()) or (r['cfg']=='RA'and 'RAC' in r['pools'].split())}
assert len(cas)==44
points=list(cas.values());source={(r['case'],r['tag']):r['sha256'] for r in read(d5/'tables/sources.csv')}
decoders={'Current':anchor,'567':parent,'A4':old,'Mix4':wk/'ReadD6','Flux8':wk/'ReadD6'}
codes={65535:'Current',567:'567',0xd5a4:'A4',0xd634:'Mix4',0xd638:'Flux8'}
identities={name:('none'if k==65535 else '0xB13E'if k==567 else '0x%04X'%k) for k,name in codes.items()}
def selected(c):return (c['seq'],int(c['qp']))in {('BQMall',27),('BasketballDrill',22),('RaceHorsesC',32)}
def folder(x):return raw/x['cid'].zfill(3)
def file0(x,name):return folder(x)/(name+'.bin')
def original(x):
 k=x['case'];f,md,_=origin0(k);h=ref[k,'0'];assert len(md)==int(x['frames']) and sha(f)==h['digest']==h['source']==x['source']
 assert count(f.read_bytes())==int(h['bits'])==int(x['ref_bits'])
 return f,md
def sync(f):
 with f.open('rb')as h:os.fsync(h.fileno())
def checkapp():
 freeze()
 profiles=json.loads((q2/'tables/guard.json').read_text())
 assert sha(anchor)==profiles['anchor']and sha(parent)==profiles['new']
 stamp=json.loads((release/'freeze.json').read_text())['provenance']
 assert stamp['work/SideObserver']==sha(observer)and stamp['work/align']==sha(align)
 assert len([x for x in points if selected(x)])==6
 assert not ({z['source']for z in co.values()}&{x['source']for x in points})
 for cfg in ('LB','RA'):
  c=[x for x in points if x['cfg']==cfg]
  assert len(c)==(28 if cfg=='LB' else 16)
  for z in by(c,lambda r:r['seq']).values():
   assert len(z)==4 and sorted(int(r['qp'])for r in z)==[22,27,32,37] and len({r['start']for r in z})==1
   assert all(int(r['frames'])==(32 if cfg=='LB'else 33)for r in z)
def setup():
 checkapp();arr=[];rows=[]
 for path in [cash,binroot,raw]:path.mkdir(parents=True,exist_ok=True)
 for x in points:
  k=x['case'];f,md=original(x)
  paths=[d5/'work'/(k+'.'+t) for t in ('rich','extra')]
  assert all(sha(path)==source[k,path.suffix[1:]]for path in paths)
  for path in paths:
   with path.open("rb") as h:os.posix_fadvise(h.fileno(),0,0,os.POSIX_FADV_DONTNEED)
  folder(x).mkdir(exist_ok=True);a=qual[k]
  arr.append(' '.join([x['cid'],x['title_id'],x['cfg'],x['frames'],x['ref_bits'],a['regular'],a['ep'],str(paths[0])])+'\n')
  rows.append(dict(**x,time=int(selected(x)),regular=a['regular'],ep=a['ep'],ref567=ref[k,'567']['digest'],rich=source[k,'rich'],extra=source[k,'extra']))
 put(where/'work/check.txt',''.join(arr));export('panel',rows)
 print('validated',len(rows),'points',sum(int(r['frames'])for r in points),'frames',sum(int(r['regular'])+int(r['ep'])for r in rows),'events')
 for name in ['locked.list','Flux_8.dat','Mix_4.dat']:
  shutil.copyfile(wk/name,cash/name);assert sha(cash/name)==sha(wk/name)
 s=(srcdir/'integer.cpp').read_text()
 a=s.index('for(auto [name,bits,tag]');b=s.index(')m.emplace_back',a)
 s=s[:a]+'for(auto [name,bits,tag]:vector<tuple<string,int,int>>{{"Mix",4,0xd634},{"Flux",8,0xd638}}'+s[b:]
 put(srcdir/'window.cpp',s);compile2('window')
 specs={key:sha(app)for key,app in dict(**decoders,reader=observer,align=align,writer=wk/'window',a4rows=wk/'a4rows').items()}
 specs['prior']=sha(dist/'frozen.json');specs['panel']=sha(tb/'panel.csv')
 put(dist/'matrix.json',json.dumps(specs,indent=2)+'\n')
if __name__=='__main__':setup()
