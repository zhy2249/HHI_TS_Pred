from calibration import *
from shape import *
def beta(v):
 h,x,y,f,z=np.moveaxis(v,-1,0)
 h=h+400.;y=y+140.
 s=h*y-x*x
 return np.clip(np.rint(np.stack([(f*y-z*x)/s,(z*h-f*x)/s],axis=-1)/step),-30,30)
def delta(v,b):
 h,x,y,f,z=np.moveaxis(v,-1,0);l,m=np.moveaxis(b,-1,0)*step
 return (l*f+m*z-.5*(h*l*l+2*x*l*m+y*m*m))/np.log(2.)
def learn(a,names,freeze=335000):
 clips=sorted({q['seq'] for q in get('bvi')if q['role']=='screen'})
 fold=np.asarray([clips.index(r['seq'])%5 if r['seq']in clips else -1 for r in get('bvi')])[a.ids]
 assert fold.min()>=0 and len(clips)==23
 ds={name:compute(a,name)for name in names};g=a.g;out={name+'-'+code:[] for name in names for code in ['W','K']}
 extra=[]
 for mid,t0,ma in roster(g):
  sel=np.flatnonzero(a.mode==mid);pool0=inputs(g,ma)
  x=a.select(mid,pool0).astype(float)
  # Public 8-bin control vs four bins times one context flag or preknown bit.
  x=np.column_stack([a.raw[sel]>>6&1,x])
  code=(fold[sel]*8+a.cfg[sel]*4+(a.raw[sel]>>7))
  order=code.argsort(kind='stable');sel=sel[order];x=x[order]
  m=a.raw[sel];y=a.y[sel];w=a.w[sel]
  ids=np.searchsorted(code[order],np.arange(41))
  Z=np.empty((len(sel),len(names),5),float)
  for h,nm in enumerate(names):
   v=ds[nm][sel];p=prob(m,v);c=np.clip(v,-64,64)/64.
   cur=w*p*(1-p);s=w*(y-p)
   Z[:,h,:]=np.stack([cur,c*cur,c*c*cur,s,c*s],axis=1)
  # A shared moment pass over all base models, stratified by sequence.
  raw=np.zeros((40,len(pool0)+1,2,len(names),5),float)
  F=Z.reshape(len(sel),-1)
  for i,(l,r)in enumerate(zip(ids,ids[1:])):
   p0=x[l:r].T@F[l:r]
   raw[i,:,1]=p0.reshape(-1,len(names),5)
   raw[i,:,0]=(F[l:r].sum(axis=0)-p0).reshape(-1,len(names),5)
  raw=raw.reshape(5,2,4,len(pool0)+1,2,len(names),5)
  raw=raw.transpose(0,1,5,3,2,4,6).reshape(5,2,len(names),len(pool0)+1,8,5)
  # Split on the source, so other QPs from the same sequence cannot appear in the fitted fold.
  total=raw.sum(axis=(0,1))
  k0=beta(total[None,...]-raw.sum(axis=1));pen=delta(raw,k0[:,None,...]).sum(axis=-1)
  full=beta(total)
  dr=pen.sum(axis=(0,1))
  for i,nm in enumerate(names):
   a0=pen[:,:,i,:].sum(axis=1)
   scores=dr[i]-.25*np.sqrt(np.sum((a0-a0.mean(axis=0))**2,axis=0))
   slots=[h for h in pointer(models/(nm+'.json'))if h['g']==g]
   kept=set()
   for row in slots:
    j=row['j']
    if not(ma>>j&1):continue
    mask=SP[row['k']]['support']|(1<<row['feature']if row.get('slope') else 0)
    for k in range(6):
     if mask>>k&1:kept.add(acodes[g,j,k])
   ok=[True]+[acodes[g,j//6,j%6]in kept for j in pool0]
   scores=np.where(ok,scores,-np.inf)
   best=int(np.argmax(scores))
   for style in ['W','K']:
    at=best if style=='W' else 0
    loc=-1 if at==0 else pool0[at-1]
    par=full[i,at].astype(int)
    if scores[at]<=0:
     out[nm+'-'+style].append([g,mid,0,0,0,-1,[]]);loc=-2;mode='none'
    else:
     mode='raw'if at==0 else simple(g,loc)
     out[nm+'-'+style].append([g,mid,3,0,0,1 if at==0 else 2+loc,par.ravel().tolist()])
    extra.append(dict(model=nm+'-'+style,group=g,gate=mid,ctx=t0,feature=loc,signal=mode,best=dr[i,at],lower=scores[at],raw=dr[i,0],folds=' '.join(f'{v:.3f}'for v in a0[:,at])))
 return out,extra
def export2(name,coef):
 savejson(models/(name+'.adj'),coef);write(work/(name+'.coef'),''.join(' '.join(map(str,[*a,*b]))+'\n'for *a,b in coef))
def fit_models(names,lab='pivot',cap=395000):
 desc=[];groups0=co.defaultdict(list)
 for g in core:
  print('learning',g,flush=True)
  found,s=learn(Events(g,'fit',cap,60282),names)
  desc.extend(s)
  for k,v in found.items():groups0[k]+=v
 for k,z in groups0.items():export2(k,z)
 save(lab+'_inputs',desc)
 subprocess.run([work/'joint','b',lab,*groups0],check=True)
 show(lab)
if __name__=='__main__':fit_models(['tI_F8','P1_6','P2_6','P3_6','F1_6','F2_6','J1_6','J2_6','J3_6','V3_6','C5_18','U5_6'])

