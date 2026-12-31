from five import *
import concurrent.futures as cf
sys.path.append(str(root/'path2/lab'))
from pack import signal,payload,count
codes={65535:'Current',0xd685:'Both',0xd671:'Readout',0xd672:'Structure',0xd673:'Neither'}
ids={'Both':'3_0','Readout':'3_1','Structure':'3_2','Neither':'3_3'}
source={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
reference={(x['i'],x['mode']):x['digest']for x in take('branch_check_points')if x['width']=='8'}
known={(x['i'],x['label']):x for x in take('bvi_bits')}
def step(i):
 a=co[i];assert a['part']=='check'
 item=source[a['source']];src=Path(item['file'])
 assert item['role']=='bvi' and 'BVI-DVC'in src.parts and src.suffix=='.bin' and sha(src)==a['source'] and a['seq']==item['seq']
 stem=wk/'factor'/i.zfill(3);fp=stem.with_suffix('.pack');tag=stem.with_suffix('.ok')
 stamp=[sha(wk/'factor5'),sha(dist/'frozen.json'),a['source']]
 if tag.exists():
  v=json.loads(tag.read_text())
  if v['stamp']==stamp and sha(stem.with_suffix('.csv'))==v['file']:return v['rows']
 with stem.with_suffix('.log').open('w') as log:subprocess.run([wk/'factor5',i,root,stem,wk/'nodes'/i.zfill(3)/'node.data'],cwd=root,check=True,stdout=log,stderr=log)
 data=src.read_bytes();den=int(a['bits']);assert 8*len(data)==den
 points=read(stem.with_suffix('.csv'));out=[]
 for x,(key,body) in zip(points,payload(data,fp,list(codes),int(a['frames'])),strict=True):
  label=codes[key];assert int(x['id'])==key and x['frames']==a['frames']and int(x['n'])==int(a['regular'])+int(a['ep'])
  enc=body if key==65535 else signal(body,0xb13e if key==567 else key)
  if key==65535:assert body==data
  digest=hashlib.sha256(enc).hexdigest()
  if label in ids:assert x['digest']==reference[i,ids[label]],label
  if label in ('Current','Both'):assert known[i,'C8'if label=='Both'else 'Current']['digest']==digest
  bits=len(enc)*8
  assert den-bits==count(data)-count(enc)
  out.append(dict(i=i,seq=a['seq'],cfg=a['cfg'],qp=a['qp'],frames=a['frames'],label=label,mark=hex(key)if key!=567 else '0xb13e',events=x['n'],rowhash=x['digest'],nominal=float(x['nominal']),payload=x['payload'],bits=bits,no_sei=count(enc),header=(len(enc)-len(body))*8,digest=digest))
 assert len(out)==5
 for v in out:
  v.update(gain=100*(int(known[i,'P128']['bits'])-v['bits'])/den,over_zero=100*(out[4]['bits']-v['bits'])/den,ideal=100*(float(known[i,'P128']['nominal'])-v['nominal'])/den)
 with stem.with_suffix('.csv').open('rb')as b:os.fsync(b.fileno())
 put(tag,json.dumps(dict(stamp=stamp,file=sha(stem.with_suffix('.csv')),rows=out)))
 fp.unlink()
 return out
def main():
 (wk/'factor').mkdir(exist_ok=True);arr=[]
 with cf.ThreadPoolExecutor(1)as pool:
  for g in pool.map(step,[i for i in co if co[i]['part']=='check']):
   arr.extend(g);print(len(arr)//5,g[0]['i'],flush=True)
 export('ab_bits',arr)
 exp=[]
 for i,rows in by(arr,lambda r:r['i']).items():
  d={x['label']:x for x in rows};m=co[i]
  ans=dict(i=i,cfg=m['cfg'],seq=m['seq'],qp=m['qp'])
  ans.update({k:d[k]['gain']for k in ids})
  ans['joint']=ans['Both']-ans['Readout']-ans['Structure']+ans['Neither']
  ans['read_extra']=ans['Both']-ans['Structure'];ans['struct_extra']=ans['Both']-ans['Readout']
  exp.append(ans)
 export('ab_points',exp)
 z=report(exp,[*ids,'joint','read_extra','struct_extra'],[])
 for r in z:
  seq=[u for u in exp if u['cfg']==r['cfg']]
  r['pos']=sum(q['joint']>0 for q in seq)
  print(r)
 export('ab_roll',z)
if __name__=='__main__':main()
