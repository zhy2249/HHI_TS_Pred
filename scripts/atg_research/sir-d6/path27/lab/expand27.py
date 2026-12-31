from pack27 import *
def check(save=True):
 q=[];A=old()[0];original=np.fromfile(work27/'reduced.i16','<i2').reshape(-1,384,16,5).astype(int)
 src=(work26/'Wide26.bin').read_bytes()
 rows=tab27('cards');assert len(rows)==4
 for row in rows:
  name=row['name'];K=int(row['K']);N=int(row['bits']);b=(work27/row['model']).read_bytes()
  assert b[:4624]==src[:4624]and b[-8880:]==src[-8880:]
  body=b[4624:-8880];assert len(body)==int(row['cells'])
  i=np.arange(1424)
  index=np.frombuffer(body[:1424],'u1').astype(int)+128*((i<168)|(i>=1203))
  pos=1424+384*(2*N+10)
  record=np.frombuffer(body[1424:pos],'u1').reshape(384,-1)
  alpha=np.frombuffer(body[pos:pos+K*64],'u1').reshape(K,2,2,16)
  if N==3:R=np.frombuffer(body[pos+K*64:],'i1').reshape(K,8)
  assert len(set(index))==384
  moves=np.zeros((1424,16,5),int)
  for c,j in enumerate(index):
   data=record[j].tobytes();m=int.from_bytes(data[:2],'little')
   assert m&127==int(A[c]>>9)
   cls=m>>7;assert cls<K
   key=int.from_bytes(data[2:-8],'little');act=int.from_bytes(data[-8:],'little')
   for k in range(16):
    r=(key>>(N*k))&((1<<N)-1);s=act>>(4*k)&15
    moves[c,k,0]=r-7 if N==4 else R[cls,r]
    for t0 in range(2):
     moves[c,k,1+2*t0]=np.int8(alpha[cls,t0,0,s])
     moves[c,k,2+2*t0]=alpha[cls,t0,1,s]
  assert np.array_equal(moves,original[int(row['model_id']),A&511])
  q.append(dict(label=name,contexts=len(index),rows=len(set(index)),left=len(set(index[168:1203])),right=len(set(np.r_[index[:168],index[1203:]])),read=len(index)*16,writes=len(index)*16*2,equal=True,hash=hashlib.sha256(moves.astype('<i2').tobytes()).hexdigest()))
 if save:save27('agreement',q)
 else:assert tab27('agreement')==[{k:str(a)for k,a in u.items()}for u in q]
 return q
if __name__=='__main__':print(check()[0])
