from encode_model import *
def cells(r,s,d0):
 p=np.arange(64,dtype='i4')*8+4;d=np.arange(128)*4-256
 key=((p>>(9-r))[:,None]<<s)+np.clip((d>>d0)+(1<<(s-1)),0,(1<<s)-1)[None,:]
 return key
def stat(mass,idx,k0):
 return np.bincount(idx.ravel(),mass.ravel(),minlength=k0)
def fit(name,table,kind):
 export=[];logs=[]
 for g,events in table.items():
  X=events
  for j,_,_ in roster(g):
   w=X[j,:,:,0,:]
   nc=w[:,:,5].sum()
   sd=w[:, :, 2:4].sum(-1);H=w[:,:,4]
   # Regularise the two conditional means toward the legacy odds. No feature fitting on CTC.
   if kind[0]=='G':
    r=int(kind[1]);s=int(kind[2]);d=int(kind[3])
    z=cells(r,s,d)
    n=1<<(r+s)
    G=stat(sd,z,n);U=stat(H,z,n)
    b=np.rint(G/(step*(U+150))).clip(-24,24).astype(int)
    # When the raw state is available, four adjacent values form the pre-selectable response word.
    export.append([g,j,r,s,d,0,b.tolist()])
   elif kind[0]=='T':
    r=int(kind[1]);s=0;d=0
    bins=1<<r;lim=64
    # ridge on [1, truncated signed model evidence], store two small coefficients
    raw=np.arange(128)*4-254;y=np.clip(raw,-lim,lim)/64.
    data=[]
    for q in range(bins):
     t=slice(q*64//bins,(q+1)*64//bins)
     sub=sd[t].sum(axis=0)/step;h0=H[t].sum(axis=0)
     A=np.stack([np.ones_like(y),y]);beta=np.linalg.solve((A*h0)@A.T+np.diag([500.,150.]),A@sub)
     data.extend(np.rint(beta).astype(int).clip(-30,30).tolist())
    export.append([g,j,r,s,d,1,data])
   else:raise ValueError()
 return export
def make(names,stem,modes):
 n=0
 arr=np.memmap(work/(stem+'.grid'),dtype=np.float64,mode='r')
 rows={tag:{}for tag in names}
 for g in core:
  for tag in names:
   size=len(tags[g])*64*128*2*6
   rows[tag][g]=arr[n:n+size].reshape(len(tags[g]),64,128,2,6)
   n+=size
 assert n==arr.size
 methods=[]
 for tag in names:
  for kind in modes:
   coef=fit(tag,rows[tag],kind);name=tag+'-'+kind
   savejson(models/(name+'.adj'),coef)
   write(work/(name+'.coef'),''.join(' '.join(map(str,[*a,*b]))+'\n'for *a,b in coef))
   methods.append(name)
 return methods
def first():
 names=(meta/'grid').read_text().split()
 test=make(names,'register',['G224','G234','G324','G225','T2','T3'])
 subprocess.run([work/'joint','b','joint',*test],check=True);show('joint')
if __name__=='__main__':first()
