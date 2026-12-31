from twentyone import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import concurrent.futures as cf
sys.path.append(str(root/'path2/lab'))
from pack import signal,payload,count
codes={65535:'Current',567:'567',0xd694:'Wave18',0xd698:'Sum21',0xd699:'Split21',0xd69a:'Thin21',0xd69b:'Share21'}
source={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
known={(r['i'],r['label']):r for r in read(root/'path18/tables/bvi_bits.csv')}
known.update({(r['i'],r['label']):r for r in read(root/'path16/tables/bvi_bits.csv')if r['label']=='Sum512'})
known.update({(r['i'],r['label']):r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'})
snapshot={r['i']:r for r in tab12('sources_check')}
def step(i):
 a=co[i];assert a['part']=='check'
 item=source[a['source']];src=Path(item['file'])
 assert item['role']=='bvi' and 'BVI-DVC'in src.parts and src.suffix=='.bin' and sha(src)==a['source'] and a['seq']==item['seq']
 stem=wk/'bvi'/i.zfill(3);fp=stem.with_suffix('.pack');tag=stem.with_suffix('.ok')
 stamp=[sha(wk/'replay21'),sha(dist/'frozen.json'),a['source']]
 if tag.exists():
  v=json.loads(tag.read_text())
  if v['stamp']==stamp and sha(stem.with_suffix('.csv'))==v['file']:return v['rows']
 q=next(z for z in tab16('keys_check') if z['i']==i)
 assert sha(work16/'keys'/i.zfill(3)/'missing')==q['new']and sha(d5/'bvi'/i.zfill(3)/'sample.extra')==q['old']and q['src']==a['source']
 v=snapshot[i];assert sha(work12/'signs'/i.zfill(3)/'phase.bin')==v['raw']and v['src']==a['source']
 with stem.with_suffix('.log').open('w') as log:subprocess.run([wk/'replay21',i,root,stem,root/'path5/work/nodes'/i.zfill(3)/'node.data',work12/'signs'/i.zfill(3)/'phase.bin',work16/'keys'/i.zfill(3)],cwd=root,check=True,stdout=log,stderr=log)
 data=src.read_bytes();den=int(a['bits']);assert 8*len(data)==den
 points=read(stem.with_suffix('.csv'));out=[]
 for x,(key,body) in zip(points,payload(data,fp,list(codes),int(a['frames'])),strict=True):
  label=codes[key];assert int(x['id'])==key and x['frames']==a['frames']and int(x['n'])==int(a['regular'])+int(a['ep'])
  enc=body if key==65535 else signal(body,0xb13e if key==567 else key)
  if key==65535:assert body==data
  digest=hashlib.sha256(enc).hexdigest()
  if label in ('Current','567','Wave18'):assert known[i,label]['digest']==digest
  if label=='Wave18':assert x['digest']==known[i,label]['rowhash']
  bits=len(enc)*8
  assert den-bits==count(data)-count(enc)
  out.append(dict(i=i,seq=a['seq'],cfg=a['cfg'],qp=a['qp'],frames=a['frames'],label=label,mark=hex(key)if key!=567 else '0xb13e',events=x['n'],rowhash=x['digest'],nominal=float(x['nominal']),payload=x['payload'],bits=bits,no_sei=count(enc),header=(len(enc)-len(body))*8,digest=digest))
 assert len(out)==7
 for v in out:
  v.update(vsSum512=100*(int(known[i,'Sum512']['bits'])-v['bits'])/den,total=100*(den-v['bits'])/den,vs567=100*(out[1]['bits']-v['bits'])/den,vsWave18=100*(out[2]['bits']-v['bits'])/den,ideal=100*(out[2]['nominal']-v['nominal'])/den,vsA4=100*(int(known[i,'A4']['bits'])-v['bits'])/den)
 with stem.with_suffix('.csv').open('rb')as b:os.fsync(b.fileno())
 put(tag,json.dumps(dict(stamp=stamp,file=sha(stem.with_suffix('.csv')),rows=out)))
 fp.unlink()
 return out
def main():
 (wk/'bvi').mkdir(exist_ok=True);arr=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for g in pool.map(step,[i for i in co if co[i]['part']=='check']):
   arr.extend(g);print(len(arr)//7,g[0]['i'],flush=True)
 export('bvi_bits',arr)
 r=report(arr,['total','vs567','vsWave18','vsSum512','ideal','vsA4'],['label'])
 for v in r:
  rows=[u for u in arr if u['label']==v['label'] and u['cfg']==v['cfg']]
  v.update(beatWave18=sum(t['vsWave18']>0 for t in rows),beatA4=sum(t['vsA4']>0 for t in rows),maxdiff=max(abs(t['vsWave18']-t['ideal']) for t in rows))
  print(v['label'],v['cfg'],*[round(v[k],6)for k in ['total','vs567','vsWave18','ideal','vsA4','beatWave18','beatA4']])
 export('bvi_charges',r)
if __name__=='__main__':main()
