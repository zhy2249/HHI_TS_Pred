from design import *
old=idx([q for q in rows(ab/'tables/points.csv')if q['run'].split('_')[-1] in ['A1','A2','A8','O09','O10','O13']],'run','case')
extra=idx([q for q in rows(d/'results/atg_e10_mixed/ma1_cross/points.csv')if q['arm']in ['NM','Merge']],'model','arm','case')
def setup(g):
 valid={255:('C',0)}
 lines=[];restr=[]
 for b,z in enumerate(['R0','H','R1']):
  for t,s in enumerate(scope):
   j=[0,50,58][b]+t;valid[j]=z,t
   lines.append(f'{j} {s}\n')
   if not b:continue
   f=root/'models'/f'{g}_{j}.inl'
   if not f.exists():f.symlink_to(('legacy'if b==1 else'bvi')+str(g)+'.inl')
   restr.append(str(j)+' 63'*[0,151,286,354][g]+'\n')
 put(meta/f'plan{g}.txt',''.join(lines));put(meta/f'{g}_restriction.txt',''.join(restr))
 return valid
def run1(g):
 model=setup(g)
 exe=ab/'bin/replay_ma';assert sha(exe)=='9a4cf9fa18038c3681f4c4df5811abb0f89817d448b51d9ebb02f89c4c600be6'
 def job(key):
  path=root/'work'/f'R1_{g}'/key
  packed=path/'packet.dat'
  cmt=ab/'traces'/str(g)/(key+'.cmt');event=s2/'traces'/key/'events.dat'
  assert sha(cmt)==rd(cmt.with_suffix('.json'))['hash'] and sha(event)==rd(event.parent/'ok.json')['digest']
  src=reference(key)
  u=run([exe,g,cmt,event,meta/f'plan{g}.txt',packed,path/'work.csv',root/'models'],path,'measure')
  assert f"verified {cat[key]['frames']} frames 25 profiles"in(path/'measure.log').read_text()
  ar=[]
  for j,v in payload(src,packed,list(model),int(cat[key]['frames'])):
   z,t=model[j]
   if not t and z=='C':assert src==v;continue
   r=point(z,g,t,key,src,signal(v,mid(z,g,t)),v)
   if z=='R0':
    if t<=5:baseline=old[f"G{g}_"+['A8','A1','A2','O09','O10','O13'][t],key]['stream']
    else:baseline=extra[str(g),'NM'if t==7 else 'Merge',key]['digest']
    assert r['digest']==baseline,(key,g,t,baseline,r['digest'])
   ar.append(r)
  assert len(ar)==24
  packed.unlink();log('ok',g,key,u['kib']);return ar
 with cf.ThreadPoolExecutor(2)as pool:allv=sum(pool.map(job,cat),[])
 write(tables/f'r1_G{g}.csv',allv);return allv
if __name__=='__main__':
 output=[]
 for g in [3,2,1]:output+=run1(g)
 write(tables/'r1_points.csv',output)

