from base import *
amp=[0,.5,.75,.875,1,1.125]
def poolmean(x,pool):
 z=co.defaultdict(list)
 for i,r in pool.items():
  z[r['cfg'],r['seq']].append(x[i])
 assert len(pool)==35 and len({k[1]for k in z})==6 and set(x)==set(pool)
 a,b=[mean(mean(v)for k,v in z.items() if k[0]==cfg)for cfg in ('LB','RA')]
 return (a+b)/2,a,b
def devdata():
 return {x['i']:x for x in get('bvi') if x['fold']=='dev'}
def preliminary():
 d=devdata();res=[]
 for epoch in range(1,5):
  z=idx(get('bv_pre'+str(epoch)),'id','task');assert len(z)==2*len(d)
  den={i:sum(float(z[i,q]['current'])for q in ['0','1']) for i in d}
  for method,slot in [('A',0),('D',6)]:
   for task in ['0','1']:
    for j,scalar in enumerate(amp):
     vals={i:100*(float(z[i,task]['original'])-float(z[i,task]['c'+str(slot+j)]))/den[i]for i in d}
     s,l,r=poolmean(vals,d)
     res.append(dict(epoch=epoch,method=method,task=task,idx=j,scale=scalar,score=s,LB=l,RA=r))
 save('bv_scales',res);decision=[]
 for method in ('A','D'):
  epochs=[]
  for epoch in range(1,5):
   r=[x for x in res if x['epoch']==epoch and x['method']==method]
   reg,ep=[max((x for x in r if x['task']==q),key=lambda w:w['score'])for q in ('0','1')]
   epochs.append((reg['score']+ep['score'],epoch,reg['idx'],ep['idx']))
  score,epoch,reg,ep=max(epochs,key=lambda x:x[0])
  decision.append(f'{epoch} {reg} {ep}\n')
  print('dev',method,epoch,amp[reg],amp[ep],score,flush=True)
 write(meta/'bv_choice.txt',''.join(decision))
def freeze():
 d=devdata();rows=get('bv_full')
 ref=by(rows,lambda x:x['id'])
 assert len(ref)==35 and all(len(v)==38 for v in ref.values())
 costs={}
 for i,rs in ref.items():
  assert sum(int(x['n'])for x in rs)==int(d[i]['regular'])+int(d[i]['ep'])
  costs[i]={k:100*sum(float(r[k])for r in rs)/int(d[i]['bits'])for k in ['current','original','c0','c1','c2','c3','c4']}
 results=[]
 for model in range(5):
  x={i:v['original']-v['c'+str(model)]for i,v in costs.items()}
  s,l,r=poolmean(x,d)
  results.append(dict(mix=model,tag=['A','A75D25','A50D50','A25D75','D'][model],score=s,LB=l,RA=r,wins=sum(v>0 for v in x.values())))
 best=max(results,key=lambda v:v['score']);mono=max((results[0],results[-1]),key=lambda v:v['score'])
 keep=mono if best['score']-mono['score']<.03 else best
 for r in results:r['picked']=int(r==keep)
 save('bv_selection',results);print(results,flush=True)
 cfg=[[int(i)for i in l.split()]for l in (meta/'bv_choice.txt').read_text().splitlines()]
 evidence=[root/'bvi_protocol.md',meta/'bv_fit.list',meta/'bv_dev.list',meta/'bv_choice.txt',t/'bvi.csv',t/'bv_scales.csv',t/'bv_selection.csv',t/'bv_full.csv',lab/'bv_engine.hpp',lab/'bv_pair.cpp',lab/'bv_score.cpp',lab/'bv_choose.py']
 for i in range(1,5):
  evidence.extend([t/f'bv_pre{i}.csv',t/f'bv_fit_{i}.csv',models/f'BV_A{i}.net',models/f'BV_D{i}.net'])
 stamp=dict(mix=keep['mix'],models={k:dict(epoch=g,regular=amp[a],ep=amp[b],sha256=sha(models/f'BV_{k}{g}.net'))for k,(g,a,b)in zip('AD',cfg)},provenance={str(f.relative_to(root)):sha(f)for f in evidence})
 write(meta/'bv_freeze.json',json.dumps(stamp,indent=2)+'\n')
def evaluate():
 decision=pointer(meta/'bv_freeze.json')
 for f,s in decision['provenance'].items():assert sha(root/f)==s,f
 panel=get('panel');d=get('bvi');old=idx(get('sources'),'case','tag');assert len(panel)==64
 assert not({v['source']for v in panel}&{v['source']for v in d})
 assert not any(a['seq'].lower()in b['seq'].lower()for a in panel for b in d)
 for f in panel:
  for tag in ['rich','extra']:
   k=f['case'];h=work/(k+'.'+tag);assert sha(h)==old[k,tag]['sha256']
   with h.open('rb')as fd:os.posix_fadvise(fd.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 write(meta/'bv_eval.list',''.join(f"{x['cid']} work/{x['case']}.rich {x['frames']}\n"for x in panel))
 print('frozen sha',sha(meta/'bv_freeze.json'),flush=True)
if __name__=='__main__':{'dev':preliminary,'freeze':freeze,'eval':evaluate}[sys.argv[1]]()
