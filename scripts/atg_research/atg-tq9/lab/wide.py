from gscore import *
def analyze(i):
 f=np.load(B/f'a{i}.npz');tu=f['tu'];u=f['idx'];z=f['signals'].astype('i4')
 fr,w,h,l,Q,In,sbt,mt,nt,scale,sh,c=tu.T
 j,n,s,y,d,e,g,idx=z.T
 assert np.array_equal(u,np.repeat(np.arange(len(c)),c))
 assert np.array_equal(j[idx==0],l)
 b=Batch.__new__(Batch);b.i=i;b.B=int(rows[i]['whole_bits']);b.l=H(l);b.n=w*h;b.I=In;b.p=fr;b.ty=mt
 b.d=F(np.ldexp(scale.astype(float),-sh));b.w=F(w*h/1024/(.57*2.**((Q+.25)/3)))
 b.e=np.cumsum(l+1)-1;b.u=np.repeat(np.arange(len(l)),l+1);loc=b.e[u]-l[u]+j
 q=np.zeros(b.e[-1]+1,'i4');q[loc]=(n+1)//2;b.o=q
 b.q=F(1/b.d);b.occ=np.load(B/'exact.npy');b.x=F(np.zeros(len(q)));b.x[loc]=abs(y+d)
 jj=np.arange(len(q))-(b.e-l)[b.u];b.k=H(keys(q,b.u,jj,b.e[b.u]-np.arange(len(q)),b.n,In))
 b.args=ptr(b.l,b.x,b.o,b.w,b.d,b.q,b.k)
 C0=dict(style=3,rate='occ',trace=True)
 _,m0,s0,y0=b.solve(**C0)
 assert np.array_equal(y0[loc],y) and np.array_equal(s0[loc],s)
 # D term at fixed sign and support using the signed projected error, never replacing it by absolute-value error
 def calc(r):
  yy=b.solve(**replace(r,**C0))[3][loc];delta=yy-y
  return np.bincount(u,delta*(2*d-delta),minlength=len(c))*b.w*100/b.B,np.bincount(u,delta*(2*e-delta),minlength=len(c))*b.w*100/b.B
 v,post=calc(MAIN);v1,p1=calc(A)
 # check exact fixed-support solutions in that same projection, signs optimized, same prices for all candidates
 opts=dict(style=4,rate='occ')
 old=b.solve(**opts);cand=b.solve(**replace(MAIN,**opts));diff=(old[:,0]-cand[:,0])*100/b.B
 for m in range(3):
  dv=np.zeros(len(c));dp=dv.copy()
  for status in (0,1):
   cfg=gconfig(m,status);D,E=calc(cfg);dv+=D*(In==status);dp+=E*(In==status)
  row=next(q for q in read(T/'robust.csv')if q['i']==str(i)and q['group']=='train'and q['mode']==str(m))
  assert np.isclose(dv.sum(),float(row['local']))and np.isclose(dp.sum(),float(row['post']))
 gs=proc(b,4,'occ')
 sets={'all':l>=0,'dct':(sbt==0)&(mt==0)&(nt==0),'other':(sbt!=0)|(mt!=0)|(nt!=0),'first':fr==0,'rest':fr!=0,'intra':In>0,'inter':In==0,'single':l==0}
 return [dict(i=i,split=k,tu=int(t.sum()),slots=int((l[t]+1).sum()),levels=int(c[t].sum()),signedNegative=int(np.sum((y+d<0)&t[u])),B=float(v[t].sum()),Bpost=float(post[t].sum()),A=float(v1[t].sum()),Apost=float(p1[t].sum()),support=float(diff[t].sum()),positive=float(v[t&(v>0)].sum()),negative=float(v[t&(v<0)].sum()),**{key:val if k=='all'else '' for key,val in gs.items()})for k,t in sets.items()]
if __name__=='__main__':
 with ProcessPoolExecutor(3)as f:ls=sum(f.map(analyze,range(6,32)),[])
 write('wide',ls)
 for select in [ids('learn'),ids('select'),ids('eval')[:-1],ids('eval')[-1:]]:
  for k in ['all','dct','other','first','rest','inter']:
   v=[q for q in ls if q['i']in select and q['split']==k]
   print(select[0],k,np.round([np.mean([q[h]for q in v])for h in ['B','Bpost','A','Apost','support']],5))
