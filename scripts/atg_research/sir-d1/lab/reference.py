from base import *
def stage():
 z=loadfile(directory/'er1/fixed_training.csv')
 h=next(q['model'] for q in z if q['group']=='3'and q['stage']=='R1')
 old=p/'e10-r1-split/models/bvi3.inl';assert sha(old)==h
 blocks=old.read_text();weights=[]
 for name,n,width in [('joint4',292,32),('joint8',62,64)]:
  data=list(map(int,re.findall('-?[0-9]+',blocks.split(name+'[')[1].split('= {',1)[1].split('};')[0])));assert len(data)==n*width
  for i in range(n):
   y=data[i*width:i*width+width]
   weights.extend(y if width==64 else [x&15 for x in y]+[x>>4 for x in y])
 write(meta/'r1.txt',' '.join(map(str,weights))+'\n')
 names=[];rows0=[]
 for k,c in ctcs().items():
  path=p/f'e10-ma1/traces/3/{k}.cmt';ok=path.is_file() and path.with_suffix('.json').exists()
  digest='';path0='-'
  if ok:
   r=json.loads(path.with_suffix('.json').read_text())
   assert r['raw']==c['source'] and r['group']==3
   assert sha(path)==r['hash']
   path0=str(path);digest=r['hash']
  names.append(k+' '+path0+'\n')
  rows0.append(dict(case=k,window=c['window'],seq=c['seq'],cfg=c['cfg'],qp=c['qp'],full=int(ok),sha256=digest))
 save('availability',rows0);write(work/'r1.txt',''.join(names))
 print(co.Counter((r['window'],r['full'])for r in rows0))
if __name__=='__main__':stage()
