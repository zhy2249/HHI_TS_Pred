import struct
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
    if x==65535:
     assert w>=2 and frags[i][1].endswith(f.read(w));prefix.append(frags[i][1][:-w])
    else:f.seek(w,1)
  assert f.tell()==packed.stat().st_size
  for x in ids:
   b=bytearray()
   for i,(pos,w)in enumerate(offset[x]):
    f.seek(pos);b+=frags[i][0]+escape(prefix[i]+f.read(w))
   b+=start
   if x==65535:assert b==src
   yield x,bytes(b)
