from core import *
from streams import nal,typ,escape,count
cases=rd(meta/'inputs.json')
prim=[1,2,4,8,14,13,11,7,15]
def pid(m,g):return m*32+g+1
def to_id(m,g):return hex(0xE800+pid(m,g))if m else 'none'
def label(m,g):return codes[m]+('_all' if g<0 else '_f%02d'%g)if m else 'Current'
def srcfile(k,m,g):
 return (root/'replay'/k/(label(m,g)+'.bin'))if m else Path(cases[k]['file'])
def profiles(allfam=True):
 return [(0,-1)]+[(m,g)for m in range(1,16)for g in range(-1,20 if allfam else 0)]
def seal():
 z=rd(meta/'freeze.json')
 assert sha(meta/'freeze.json')=='1bd968542ed6b062483b97b30f3d08a79728ac282522c366d67bb7302bb2a54a'
 for f in ('plan.md','tables/cases.csv','lab/features.h','lab/fit.cpp','tables/banks.csv','lab/snapshot.h','lab/family.h','lab/odds.h','metadata/train.lst','lab/data.h'):
  assert z['digest'][f]==sha(root/f),f
 for a in rows(tables/'banks.csv'):
  assert a['sha256']==sha(root/'models'/(a['mask']+'_'+a['family']+'.txt'))
 return z
def packet(v):return hashlib.sha256(v).hexdigest()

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
def one(k,t,folder=None):
 external=folder is not None
 hold=t['role']=='test'
 dest=folder if external else root/'replay'/k
 dest.mkdir(exist_ok=True,parents=True)
 evt=dest/'events.dat'if external else root/'traces'/k/'events.dat'
 binary=root/'bin/replay'
 ref=Path(t['file']).read_bytes()
 assert packet(ref)==t['sha256']
 if not external:assert sha(evt)==rd(evt.parent/'ok.json')['digest']
 identity=dict(trace=sha(evt),base=t['sha256'],executable=sha(binary),release=sha(meta/'freeze.json'),role=t['role'],code=sha(lab/'ledger.py'))
 fin=dest/'ok.json'
 if fin.is_file():
  prev=rd(fin);assert identity==prev['job']
  assert prev['table']==sha(dest/'points.csv') and prev['work']==sha(dest/'work.csv')
  return rows(dest/'points.csv')
 packed=dest/'packet.tmp'
 prog=run([binary,evt,root/'models',packed,dest/'work.csv',t['role']],dest,'price',10)
 desc=(dest/'price.log').read_text();lst=profiles(hold);frames=int(t['frames'])
 assert f'verified {frames} frames {len(lst)} profiles' in desc,desc
 assert len(rows(dest/'work.csv'))==300
 fragments=[];count0=count(ref)
 start=bytearray()
 for a,b in nal(ref):
  if typ(b)&8:
   h=1+(b[0]&1);body=b[h:];raw=body.replace(b'\0\0\3',b'\0\0')
   assert escape(raw)==body
   fragments.append((bytes(start+a+b[:h]),raw))
   start=bytearray()
  else:start+=a+b
 assert len(fragments)==frames
 # Store per-frame offsets to avoid holding a complete pass over all arms.
 offsets={j:[]for j in lst};prefix=[]
 with packed.open('rb')as f:
  for i in range(frames):
   for pair in lst:
    mode,L=struct.unpack('<II',f.read(8));assert mode==pid(*pair)
    offsets[pair].append((f.tell(),L))
    if not mode:
     source=fragments[i][1];chunk=f.read(L);assert L and source.endswith(chunk)
     prefix.append(source[:-L])
    else:f.seek(L,1)
  assert f.tell()==packed.stat().st_size
  out=[]
  for m,g in lst:
   body=bytearray()
   for i,(p,L) in enumerate(offsets[m,g]):
    f.seek(p);chunk=f.read(L);assert len(chunk)==L
    body+=fragments[i][0]+escape(prefix[i]+chunk)
   body+=start
   if not m:assert body==ref
   final=signal(bytes(body),0xE800+pid(m,g))if m else bytes(body)
   ns=count(final);head=len(final)-len(body)
   assert ns==count0+8*(len(final)-len(ref))
   if hold and m and not external:(dest/(label(m,g)+'.bin')).write_bytes(final)
   if external and (dest.parent/label(m,g)/'v.bin').is_file():
    assert (dest.parent/label(m,g)/'v.bin').read_bytes()==final,(m,g)
   out.append(dict(case=k,role=t['role'],cfg=t['config'],seq=t['seq'],qp=t['qp'],frames=frames,start=t['start'],mask=m,model=codes[m],scope=g,method=label(m,g),marker=to_id(m,g),bits=ns,ref_bits=count0,signal_bits=head*8,bytes=len(final),delta_pct=100*(ns/count0-1),stream=packet(final),reference=t['sha256']))
 write(dest/'points.csv',out)
 put(fin,dict(job=identity,usage=prog,table=sha(dest/'points.csv'),work=sha(dest/'work.csv'),baseline='exact',inverse=True))
 packed.unlink()
 log('verified',k,frames,len(lst),round(prog['cpu'],2),prog['kib'])
 return out
def main():
 seal()
 for role in ['dev','test']:
  src=[(k,r)for k,r in cases.items()if r['role']==role]
  block=[]
  for k,t in src:block+=one(k,t)
  work=[]
  for k,t in src:
   for item in rows(root/'replay'/k/'work.csv'):work.append(dict(case=k,cfg=t['config'],seq=t['seq'],qp=t['qp'],**item))
  assert len(block)==len(src)*len(profiles(role=='test'))
  write(tables/(role+'_bits.csv'),block);write(tables/(role+'_work.csv'),work)
  log('complete',role,len(block))
if __name__=='__main__':main()
