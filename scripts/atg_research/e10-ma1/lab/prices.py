from config import *
from streams import count,nal,escape,typ
def signal(data,version):
 out=bytearray();n=0
 for pre,u in nal(data):
    if typ(u)==17:
        n+=1;head=u[:1+(u[0]&1)]
        raw=u[len(head):].replace(b'\0\0\3',b'\0\0');x=int.from_bytes(raw,'big')
        k=(x&-x).bit_length()-1
        assert 0<=k<8 and not ((x>>(k+1))&1)
        x=(((x>>(k+2))<<25)|(1<<24)|(1<<16)|version)*2+1
        u=head+escape((x<<k).to_bytes(len(raw)+3,'big'))
    out+=pre+u
 assert n>=1
 return bytes(out)
orig={(int(v['variant'][-1]),v['case']):v for v in rows(meta/'m1points.csv')if v['variant']in ('prod1','prod2','prod3')and v['anchor']=='ref'}
assert len(orig)==48
def bytehash(a):return hashlib.sha256(a).hexdigest()
def payload(src,packed,ids,frames):
 start=bytearray();frags=[];offset={i:[]for i in ids}
 for a,b in nal(src):
  if typ(b)&8:
   h=1+(b[0]&1);p0=b[h:];u=p0.replace(b'\0\0\3',b'\0\0')
   assert escape(u)==p0
   frags.append((bytes(start+a+b[:h]),u));start=bytearray()
  else:start+=a+b
 assert len(frags)==frames
 prefix=[]
 with packed.open('rb')as f:
  for i in range(frames):
   for x in ids:
    j,w=struct.unpack('<II',f.read(8));assert j==x
    offset[x].append((f.tell(),w))
    if x==255:
     assert w>=2 and frags[i][1].endswith(f.read(w));prefix.append(frags[i][1][:-w])
    else:f.seek(w,1)
  assert f.tell()==packed.stat().st_size
  for x in ids:
   b=bytearray()
   for i,(pos,w)in enumerate(offset[x]):
    f.seek(pos);b+=frags[i][0]+escape(prefix[i]+f.read(w))
   b+=start
   if x==255:assert b==src
   yield x,bytes(b)
def folder(g,k):return root/'replay'/str(g)/k
def single(g,k,stage,external=None):
 t=cases[k]if external is None else external
 ext=external is not None
 a=folder(g,k) if not ext else Path(t['folder']);a.mkdir(parents=True,exist_ok=True)
 src=Path(t['file']).read_bytes();assert bytehash(src)==t['sha256']
 ids=[255]+(list(specs())if stage=='A'else extra(g))
 path=meta/(stage+(''if stage=='A'else str(g))+'.txt')
 cmt=root/'traces'/str(g)/(k+'.cmt')if not ext else a/'sample.cmt'
 trace=s2/'traces'/k/'events.dat'if not ext else a/'events.dat'
 data=a/(stage+'.tmp');fin=a/(stage+'.json');summary=a/(stage+'_points.csv');stat=a/(stage+'_work.csv')
 sig=dict(cmt=sha(cmt),trace=sha(trace),program=sha(root/'bin/replay_ma'),plan=sha(path),source=t['sha256'],frozen=sha(meta/f'G{g}.frozen.json')if stage=='B'else'original')
 if not ext:
  assert sig['cmt']==rd(cmt.with_suffix('.json'))['hash']
  assert sig['trace']==rd(trace.parent/'ok.json')['digest']
 if fin.exists():
  r=rd(fin);assert r['hash']==sig and sha(summary)==r['points'] and sha(stat)==r['stats']
  return rows(summary)
 frames=int(t['frames'])
 usage=run([root/'bin/replay_ma',g,cmt,trace,path,data,stat,root/'models'],a,stage,8)
 assert f'verified {frames} frames {len(ids)} profiles' in (a/(stage+'.log')).read_text()
 costs=rows(stat);assert len(costs)==20*(len(ids)-1)
 cur=count(src)
 out=[]
 for x,b in payload(src,data,ids,frames):
  if x==255:continue
  active=choices(g,x);vv=[y for y in costs if int(y['id'])==x]
  for y in vv:
   if not ((active>>int(y['family']))&1):assert int(y['applied'])==int(y['changed'])==int(y['feedback'])==0
  v=signal(b,identifier(g,x));charge=count(v)
  assert charge-cur==8*(len(v)-len(src))
  assert len(v)-len(b)==3*sum(typ(f)==17 for _,f in nal(src))
  fp=bytehash(v)
  if t['role']=='test'and not ext:
   if x==0:
    r=orig[g,k];assert r['anchor_sha256']==t['sha256'] and fp==r['test_sha256'] and int(r['test_bits'])==charge,(k,g,fp,r['test_sha256'])
   (a/(str(x)+'.bin')).write_bytes(v)
  if ext:
   f=a.parent/label(g,x)/'v.bin'
   if f.is_file():assert f.read_bytes()==v,(g,x)
  detail={h:sum(int(y[h])for y in vv)for h in ['regular','applied','changed','feedback','reads','comparisons']}
  out.append(dict(cfg=t['config'],seq=t['seq'],case=k,role=t['role'],qp=t['qp'],frames=frames,group=g,id=x,run=label(g,x),scope=hex(active),sps=hex(identifier(g,x)),ref_bits=cur,bits=charge,signal_bits=8*(len(v)-len(b)),delta_pct=100*(charge/cur-1),file_bytes=len(v),reference=t['sha256'],stream=fp,**detail,max_reads=max(int(y['max_reads'])for y in vv)))
 write(summary,out)
 put(fin,dict(hash=sig,usage=usage,points=sha(summary),stats=sha(stat)))
 data.unlink()
 log(stage,g,k,len(out),'match',round(usage['cpu'],2))
 return out
def main(stage,g):
 if stage=='B':
  old0=rd(meta/f'G{g}.frozen.json')
  assert all(sha(root/'models'/f)==v for f,v in old0.items())
  put(meta/f'B{g}.txt',''.join(f'{j} {choices(g,j)}\n'for j in extra(g)))
 for role in ['dev','test']:
  z=[r for k,t in cases.items()if t['role']==role for r in single(g,k,stage)]
  write(tables/f'{stage}{g}_{role}.csv',z)
  log('done',stage,g,role,len(z))
if __name__=='__main__':
 for g in map(int,sys.argv[2:]):main(sys.argv[1],g)
