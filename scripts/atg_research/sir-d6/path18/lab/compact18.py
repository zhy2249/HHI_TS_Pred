from trajectory18 import *
def combine(k,r,label,d=work18):
 assert k in ('i','v')
 b=Parts();w0=b.buf[36336:36352];alpha=np.array([0,2,4,8,16,32,64,128,192,224,240,248,252,254,255,0],dtype='u1')
 def view(key):
  v=Parts();v.buf[:]=np.fromfile(d/(key+'.dat'),'u1');return v
 head=view(f'A{k}_100_256_12');motion=view('M4');lift=view('L4')
 nr=field(k,r)
 inp=(d/(nr+('.map'if k=='i'else'.four'))).read_bytes()
 assert len(inp)==(5632 if k=='i' else 7168)
 if k=='v':
  z=np.frombuffer(inp,dtype='<u2',count=1536)
  v=np.frombuffer(inp,dtype='u1',offset=3072).reshape(512,8)
  vals=split4(v)[z&1023]*(1<<(z>>10).astype(int))[:,None]
  assert np.array_equal(vals,np.fromfile(d/(nr+'.exp'),'<i2').reshape(1536,16))
 else:
  a=np.frombuffer(inp,dtype='u1',count=1536)
  v=np.frombuffer(inp,dtype='i1',offset=1536).reshape(256,16)
  vals=v[a].astype(int)*8
 w=np.fromfile(d/'Q16r.pack','u1')
 c=w[:768].reshape(384,2)
 ids=w[768:6912].reshape(768,8);table=w[6912:].reshape(16,16)
 assert np.array_equal(table[c.reshape(-1,1),split4(ids,0)],view('Q16r').T[:,24:].reshape(768,16))
 tab=np.stack([w0[table&15],alpha[table>>4]],axis=1)
 assert np.all(head.prior[:,8:]==119)and (head.prior[:,:8]>>4==7).all()
 sa=join4((head.prior[:,:8]&15).astype(int)-7)
 atom=np.c_[head.read,sa].astype('u1')
 reg=lift.lift[128:].view('i1').reshape(256,16)
 lean=join4(reg.astype(int))
 move=join4(motion.move.astype(int)//13,8)
 assert np.array_equal(split4(move,8)*13,motion.move)
 blob=inp+b''.join([q.tobytes()for q in [head.A,atom,join4(c.astype(int),0),ids,tab,b.e,b.plus,b.code,lift.lift[:128],lean,move]])
 assert len(blob)==(28112 if k=='i'else 29648)
 dump(d/(label+'.bin'),blob)
 return dict(name=label,code=k,epoch=r,recipe=key(k,r),nbytes=len(blob),inputlen=len(inp),directions=atom.nbytes,lookup=2848,updates=768*8+384+512,rest=1584,codebook=3072,lift=2176,motion=1152,hash=sha(d/(label+'.bin')))
if __name__=='__main__':
 for s in sys.argv[1:]:
  k,r,label=s.split(',');print(combine(k,int(r),label))
