from core import *
from pack import signal,payload,count
E=p/'e10-r0123';A=p/'e10-ma1';S=p/'e10-st2';N=p/'e10-n65423'
R=d/'results/atg_e10_mixed';models=root/'models'
cat={r['case']:r for r in rows(meta/'catalog.csv')}
cases=rd(meta/'inputs.json')
cohorts=(1,2,3)
def idx(x,*names):
 a={tuple(v[n]for n in names):v for v in x};assert len(a)==len(x);return a
def arch(n):return rows(E/'tables'/(n+'.csv'))
def get(n):return rows(tables/(n+'.csv'))
def ref(k):
 a=Path(cases[k]['file']);assert sha(a)==cat[k]['source'];return a
def events(k):return S/'traces'/k/'events.dat'
def wd(k):return root/'work'/k
def checked():
 table=[r for r in arch('fixed_training') if r['stage']=='R1'];assert len(table)==3
 for r in table:
  g=int(r['group']);assert sha(models/f'bvi{g}.inl')==r['model']
  assert r['points']=='137'and r['frames']=='3110'and sha(meta/f'{g}_families.txt')==sha(A/f'metadata/{g}_families.txt')
 write(tables/'frozen.csv',table)
 v=idx([r for r in arch('verified')if r['stage']=='R1'],'case','method')
 assert len(v)==384
 a=[r for r in arch('points')if r['stage']=='R1']
 assert len(a)==384
 funcs={g:sha(E/f'bin/R1_{g}/DecoderApp')for g in cohorts}
 for q in a:
  k=q['case'];z=v[k,q['method']];v0=E/'streams'/q['method']/(k+'.bin')
  assert q['source']==cat[k]['source'] and z['app']==funcs[int(q['group'])] and sha(v0)==z['stream']==q['digest']
  assert count(v0.read_bytes())==int(q['bits'])and z['verified']==cat[k]['frames']and z['status']=='0'
 write(tables/'original.csv',a);write(tables/'original_decoded.csv',list(v.values()))
 log('R1 verified',len(a))
def stage(k,i):
 q=wd(k);stamp=q/'aligned.json';out=q/'banks.dat';app=root/'bin/derive';file=N/'traces'/k/'n5.dat'
 if stamp.is_file() and out.is_file():
  r=rd(stamp);assert sha(out)==r['data']and r['exe']==sha(app);return r
 f=[A/f'traces/{g}/{k}.cmt'for g in cohorts]
 for x in f:assert sha(x)==rd(x.with_suffix('.json'))['hash']
 a0=rd(file.parent/'ok.json')
 assert a0['trial']['src']==sha(ref(k))==cat[k]['source']and a0['digests'][3]==sha(file)
 assert sha(events(k))==rd(events(k).parent/'ok.json')['digest']
 mr=run([app,events(k),file,out,*f,*[models/f'bvi{g}.inl'for g in cohorts],*[meta/f'{g}_families.txt' for g in cohorts],q/'cost.csv'],q,'align',2*i)
 n,frames,*slot=(q/'align.log').read_text().strip().split()
 assert out.stat().st_size==14*int(n) and cat[k]['frames']==frames
 o=dict(case=k,regular=n,frames=frames,slots=' '.join(slot),exe=sha(app),data=sha(out),trace=sha(events(k)),level=a0['digests'][3],cost=sha(q/'cost.csv'),**mr)
 put(stamp,o)
 for x in f+[out,events(k),file]:cold(x)
 log('aligned',k,n,mr['kib'])
 return o
if __name__=='__main__':
 checked()
 def lane(i):return [stage(k,i) for k in list(cat)[i::2]]
 with cf.ThreadPoolExecutor(2)as pool:a=sum(pool.map(lane,range(2)),[])
 write(tables/'aligned.csv',a);write(tables/'usage.csv',[dict(case=k,cfg=cat[k]['config'],**q)for k in cat for q in rows(wd(k)/'cost.csv')])
 log('matched',sum(int(v['regular'])for v in a));os.sync()

