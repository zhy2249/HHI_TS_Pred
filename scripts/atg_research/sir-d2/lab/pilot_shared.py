from pilot_fold import *
def loadc(name):
 terms=[]
 for l0 in (models/(name+'.coeff')).read_text().splitlines():
  l=l0.split();g,i,m=map(int,l[:3]);c=float(l[3]);k=1<<m.bit_count()
  w=np.array(l[4:4+k],float);h=np.array(l[4+k:],float);assert k==len(h)
  terms.append((g,i,m,c,w,h))
 return terms
def ordered(w,h,style):
 a=np.arange(len(w));order=[]
 for b in range(lg(len(w))):
  ix=a[a>>b&1==0];iy=ix+(1<<b)
  v=w[iy]-w[ix];m=h[iy]*h[ix]/(h[iy]+h[ix])
  order.append((float((m*(v**2)).sum()/m.sum()),int(m@v<0),b))
 if style=='raw':order=[(0,0,i)for i in range(len(order))]
 else:order.sort(reverse=style=='strong')
 ix=sum((a>>i&1^s)<<j for i,(_,s,j)in enumerate(order))
 return ix,order
def shape(terms,bits,r,style):
 # Choose one template dictionary for every task. A low-axis index selects one element of the shared vector.
 bsize=1<<r
 data=[];mass=[];which=[];slices=[];offset=[];idxlist=[];ops=[]
 for ii,(g,j,m,c,w,h)in enumerate(terms):
  if not m:continue
  ix,o=ordered(w,h,style);z0=w[ix];hh=h[ix];k=len(z0)
  if k<bsize:z0=np.tile(z0,bsize//k);hh=np.tile(hh,bsize//k)/(bsize//k)
  data.extend((z0-round(c)).reshape(-1,bsize));mass.extend(hh.reshape(-1,bsize));offset.append(round(c))
  which.extend([len(idxlist)]*(len(z0)//bsize));slices.append(ii);idxlist.append(ix);ops.append(o)
 v=np.asarray(data);h=np.asarray(mass);ix=np.asarray(which);m=len(offset)
 add=lambda z:np.bincount(ix,weights=z.sum(1),minlength=m)
 # Balance global fitting across syntax families to avoid a single one dominating.
 h/=np.maximum(1,(add(h)[ix,None]/12000)**.55)
 rms=np.sqrt(add(v*v*h)/add(h))
 scales=np.rint(np.log2(np.maximum(.01,rms/4))).clip(0,5).astype(int)
 all0=v/scales0(scales,ix)
 C=learn(all0,h*scales0(scales,ix)**2,1<<bits,15,14)
 def assign(C):
  score=np.full(m,np.inf);out=np.zeros(len(v),int);x0=scales.copy()
  for j in range(6):
   y=nearest(v/2**j,h,C);err=add(h*(v-C[y]*2**j)**2)
   mask=err<score
   x0[mask]=j;score[mask]=err[mask];out[mask[ix]]=y[mask[ix]]
  return out,x0
 for _ in range(10):
  codes,scales=assign(C);amp=scales0(scales,ix)
  # Intercept is paid once per known active path
  dr=np.rint(add(h*(v-amp*C[codes]))/add(h))
  offset=offset+dr;v-=dr[ix,None]
  for j in range(bsize):
   b=np.bincount(codes,h[:,j]*v[:,j]*amp[:,0],minlength=len(C))
   a=np.bincount(codes,h[:,j]*amp[:,0]**2,minlength=len(C))
   C[1:,j]=np.rint(np.divide(b,a,out=C[:,j].copy(),where=a>0)).clip(-15,15)[1:]
 codes,scales=assign(C)
 q=C[codes]*scales0(scales,ix)+np.array(offset)[ix,None]
 pred=[np.rint(w).astype(int)for g,j,b,c,w,h in terms]
 z={}
 for jj,k in enumerate(slices):
  a=idxlist[jj];pred[k][a]=q[ix==jj].ravel()[:len(a)]
  z[k]=dict(order=[j for _,_,j in ops[jj]],flip=sum(s<<i for i,(_,s,j)in enumerate(ops[jj])),level=int(scales[jj]),offset=int(offset[jj]),refs=codes[ix==jj].tolist())
 return pred,z,C.astype(int).tolist()
def scales0(scale,ix):return 2**scale[ix,None]
def quant(w,h,bits):
 if bits==8:return np.rint(w).astype(int)
 best=1e50
 for step in [1,2,4,8,16,32]:
  c=np.rint(h@w/h.sum())
  for center in [c,np.rint((w.max()+w.min())/2)]:
   v=np.clip(np.rint((w-center)/step),-(1<<(bits-1)),(1<<(bits-1))-1)*step+center
   loss=h@((v-w)**2)
   if loss<best:best=loss;out=v
 return out.astype(int)
def emit2(name,fmt,style='weak'):
 terms=loadc(name)
 typ=fmt[0];k=int(fmt[1:]);label=name+'_'+fmt+('_'+style if style!='weak' else'')
 if typ=='F':
  pred=[quant(w,h,k) for g,j,b,c,w,h in terms];q0={};c0=[]
 else:
  pred,q0,c0=shape(terms,k,int(typ),style)
 lines=[];arr=[]
 for i,(g,j,mask,c,w,h)in enumerate(terms):
  lines.append(' '.join(map(str,[g,j,mask,0,*pred[i]]))+'\n')
  if mask:
   if q0:arr.append(dict(g=g,j=j,mask=mask,**q0[i]))
   else:arr.append(dict(g=g,j=j,mask=mask,val=pred[i].tolist()))
  else:arr.append(dict(g=g,j=j,mask=mask,offset=int(pred[i][0])))
 write(models/(label+'.indexed'),''.join(lines))
 write(models/(label+'.json'),json.dumps(dict(tag=label,book=c0,code=arr),separators=(',',':')))
 active=[a for a in arr if a['mask']];score=sum(1<<x['mask'].bit_count()for x in active)
 if q0:payload=math.ceil(k*sum(len(x['refs'])for x in active)/8)
 else:payload=math.ceil(score*k/8)
 regs=math.ceil(len(c0)*(len(c0[0])if c0 else 0)*5/8)
 rows0=dict(name=label,input=name,scheme=fmt,style=style,depth_bits=sum(x['mask'].bit_count() for x in active),queries=len(active),cells=score,params=payload,book_B=regs,payload=payload+regs)
 save(t/(label+'_record.csv'),[rows0]);print(label,rows0['payload'],flush=True)
if __name__=='__main__':
 for n in sys.argv[1:]:
  for mode in (['F8','F4','26','28','36']if n in ['tI','tP','tB','tL']else['F8','28']):
   emit2(n,mode)

