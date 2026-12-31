from merge15 import *
# Two consumers of the same path. A packs 512 direct vectors. B packs 384 four-bit vectors.
choices={'Arc512':('A512',512,False,0xd68f),'Arc384':('B384',384,True,0xd65f)}
def nibbles(a):
 a=a.astype('i');assert np.max(np.abs(a))<=7
 return ((a[:,::2]+7)+16*(a[:,1::2]+7)).astype('u1')
def reduce4(x):
 d=np.ceil(np.log2(np.maximum(1.,np.max(abs(x),axis=1)/7))).astype(int)
 y=(x/(1<<d)[:,None]).astype('i')
 assert np.array_equal(y*(1<<d)[:,None],x)and np.max(d)<=15
 return nibbles(y),d
def material(name):
 key,k,four,mark=choices[name]
 mode=key+'_0_cover_t4_'+str(k)+'_256'
 u=work15/(key+'.dat');d=np.fromfile(u,dtype='u1')
 b,cmap,stop,state,T,e,alpha,bias,W=readold()
 assert np.array_equal(b[50424:50440],d[50424:50440])and np.array_equal(b[85352:],d[85352:])
 exp=np.stack([d[:1528]&15,d[:1528]>>4],axis=1).ravel().astype(int)
 terms=d[1528:50424].view('i1').reshape(-1,16)*(1<<exp[:,None])
 inp=terms[:1536];used=np.max(abs(inp),axis=1)>0
 table=np.vstack([np.zeros(16,int),inp[used]])
 imap=np.cumsum(used)*used
 assert len(table)==916 and np.array_equal(table[imap],inp)
 if four:
  v,step=reduce4(table)
  imap+=1024*step[imap]
 else:
  v=(table/8).astype('i1')
  assert (v.astype(int)*8==table).all()
 x,group=dec(bundles[key][0])
 g,direction,states=encode(x,alpha,bias)
 assert len(x)==k and np.array_equal(x[group,:16],terms[1536:2960])
 keep=np.stack((np.ones(N,bool),~stop),axis=1)
 assert np.array_equal(states[group][keep],d[50440:85352].reshape(-1,16))
 if four:direction,g=reduce4(x[:,:16])
 head=(work15/(mode+'.head')).read_bytes()
 tags=np.frombuffer(head,dtype='<u2',count=N)
 assert np.array_equal(tags.astype(int)-1,group)
 shifts=np.frombuffer(head,dtype='u1',count=k+1,offset=2*N)[1:].astype(int)
 r=np.frombuffer(head,dtype='i1',offset=2*N+k+1).reshape(k+1,32)[1:].astype('i')
 assert np.max(abs(r))<=7 and min(shifts)>=6 and max(shifts)<=13
 mix=(7+r[:,:16]+16*(7+r[:,16:])).astype('u1')
 pack=np.concatenate([direction.view('u1'),mix,states.reshape(k,-1)],axis=1)
 addresses=group.astype(int)+512*g[group]+8192*(shifts[group]-6)
 assert np.max(addresses)<65536
 payload=b''.join([imap.astype('<u2').tobytes(),v.tobytes(),addresses.astype('<u2').tobytes(),pack.tobytes(),d[1480:1528].tobytes(),d[1528+2960*16:50424].tobytes(),d[50424:50440].tobytes(),d[85352:].tobytes()])
 out=work15/(name+'.dat')
 dump(out,payload)
 return dict(label=name,mark=hex(mark),tag=mode,slots=k,base=22235,keys=3072+2848,inputs=v.nbytes,record=pack.nbytes,remaining=48+96*16+16+9600,net=len(payload),forecast=1715,sign=108,cal=321,border=637,selector=796,fixed=22235+len(payload)+1715+108+321+637+796,digest=sha(out))
def main():
 x=[material(k)for k in choices]
 for u in x:print(u)
 save15('layout',x)
if __name__=='__main__':main()
