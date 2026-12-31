from fourteen import *
from ctc13 import check_executables,selected,points,manifest,original,folder,verifylog,file0,decoders,run_log
import concurrent.futures as cf
methods=['Current','567','PrismS','Index','Rank']
def trial():
 check_executables()
 meta={(x['cid'],x['label']):x for x in tab13('ctc')}
 apps={k:decoders[k] if k in decoders else work14/('Read14'+k)for k in methods}
 stamp={name:sha(a)for name,a in apps.items()}
 assert len(set(stamp.values()))==5
 sig=json.loads((pub14/'fixed.json').read_text())
 for k,b in sig['files'].items():assert sha(root/k)==b
 assert all(sig['files'][str(apps[k].relative_to(root))]==stamp[k]for k in ('Rank','Index'))
 for k in methods[:3]:assert stamp[k]==manifest[k]
 def lane(cfg,core):
  rows=[]
  for x in sorted((v for v in points if v['cfg']==cfg and selected(v)),key=lambda v:v['qp']):
   _,truth=original(x);cid=x['cid'];f=work14/'cpu'/cid.zfill(3);f.mkdir(parents=True,exist_ok=True)
   for cycle in range(6):
    order=list(range(5))if not cycle else [(cycle-1+j)%5 for j in [0,1,4,2,3]]
    if cfg=='RA':order.reverse()
    for slot,u in enumerate(order):
     name=methods[u];label=methods[min(u,2)];v=meta[cid,label];stream=file0(x,label);assert sha(stream)==v['stream']
     path=f/f'{cycle}{name}.log';st=path.with_suffix('.json')
     info=dict(cid=cid,seq=x['seq'],qp=x['qp'],cfg=cfg,cycle=cycle,slot=slot,core=core,name=name,label=label,app=stamp[name],stream=v['stream'])
     if st.exists():
      item=json.loads(st.read_text());assert all(item[k]==val for k,val in info.items())
     else:
      stats=run_log(['taskset','-c',str(core),apps[name],'-b',stream,'--SEIDecodedPictureHash=1'],root,path)
      item=dict(**info,**stats,**verifylog(path,truth,label));put(st,json.dumps(item))
     assert verifylog(path,truth,label)['log']==item['log']and item['checked']==int(x['frames'])
     rows.append(item)
    print(cfg,x['seq'],cycle,' '.join(z['name']+'='+str(round(z['cpu'],3))for z in rows[-5:]),flush=True)
  return rows
 with cf.ThreadPoolExecutor(2)as pool:
  futures=[pool.submit(lane,'LB',2),pool.submit(lane,'RA',6)]
  out=sum([f.result()for f in futures],[])
 save14('native',out)
def freeze():
 assert sha(pub13/'frozen.json')=='68dd6c0d919abf06143623a558632c251f259cd35ef833ee059eedc3db44c13c'
 a=[pub13/'frozen.json',pub13/'matrix13.json',tb13/'panel.csv',tb13/'ctc.csv',tb13/'bd_summary.csv']
 a.extend(work14/k for k in ['Read14Rank','Read14Index','exact1.dat','exact2.dat'])
 a.extend(lab14/k for k in 'cost14.py cost14.cpp shape14.py shape14.cpp fold14.py addr14.hpp proof14.cpp shape14.hpp packed14.hpp direct14.hpp reader14.hpp make14.py decoder14.cpp clock14.py'.split())
 a.extend(tb14/k for k in ['shape.csv','shape_summary.csv','nominal.csv','times.csv'])
 assert (r14/'logs/proof').read_text().splitlines()==['layout 1 76870','layout 2 86516','agree 31765801']
 s=json.dumps(dict(id='SIR-D6-14-EXACT',parent='PrismS 0xd65d',scope='Same six historical timings, original PrismS file for both equivalent builds, also Current 567 and PrismS. No new CTC capture or encoding. 5 position-balanced runs after warmup.',files={str(k.relative_to(root)):sha(k)for k in a}),indent=2)+'\n'
 dst=pub14/'fixed.json'
 if dst.exists():assert dst.read_text()==s
 else:put(dst,s)
 print(sha(dst),flush=True)
if __name__=='__main__':freeze();trial()
