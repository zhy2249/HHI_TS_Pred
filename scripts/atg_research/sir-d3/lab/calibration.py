from encode_model import *
def flat(name,g):
 table=np.zeros((width[g],256),int)
 for q in pointer(models/(name+'.json')):
  if q['g']==g:table[q['j'],:64]=direct(q)
 return table
def compute(a,name):
 g=a.g
 if name=='tI_F8':return a.d.astype(int)
 table=flat(name,g)
 y=np.zeros(len(a.d),int)
 for j in range(width[g]):
  b,m,_=T[g,j];v=a.a[:,j]
  y+=(b*(v!=255).astype(int)+np.array(m)[a.task]*table[j,v])
 return y
def train(data,base,lab,lamb):
 md=data.mode
 d=compute(data,base)
 p0=prob(data.raw,d)
 z=lab(data,d)
 def agg(v):return np.bincount(z,data.w*v,minlength=2048)
 v=p0*(1-p0);G=agg(data.y-p0);H=agg(v)
 return np.clip(np.rint(G/(H+lamb)/step),-24,24).astype(int)
def checks():
 raw={}
 choices={
 'base':lambda a,d:a.mode,
 'row':lambda a,d:8*a.mode+(a.raw>>6),
 'evidence':lambda a,d:(a.mode<<3)+np.clip((d+64)>>4,0,7),
 'coherence':lambda a,d:(a.mode<<2)+2*(a.raw>255)+(d>0),
 'joint':lambda a,d:(a.mode<<4)+((a.raw>>7)<<2)+np.clip((d+32)>>4,0,3),
 'state':lambda a,d:(a.mode<<3)+np.clip(((a.raw>>6)+((d+32)>>6)),0,7),
 'slope':lambda a,d:(a.mode<<1)+(d>0),
 }
 res=[]
 for g in core:
  a=Events(g,cap=0);v=Events(g,'dev',0)
  for base in ['tI_F8','P3_6','F2_6','C5_18']:
   k=compute(a,base);k2=compute(v,base)
   pr0=prob(a.raw,k);vv=loss(prob(v.raw,k2),v.y)
   for name,lab in choices.items():
    z=lab(a,k);tgt=lab(v,k2)
    def agg(y):return np.bincount(z,a.w*y,minlength=2048)
    G=agg(a.y-pr0);H=agg(pr0*(1-pr0))
    for L in [150,1500]:
     vote=np.clip(np.rint(G/(H+L)/step),-24,24).astype(int)
     key=f'{base}_{name}_{L}'
     p1=prob(v.raw,k2+vote[tgt]);ll=loss(p1,v.y)
     for c in (0,1):
      w=v.w*(v.cfg==c)
      res.append(dict(base=base,type=name,pen=L,cfg=c,group=g,n=round(w.sum()),parent=w@(v.b-v.ref),before=w@(v.b-vv),new=w@(v.b-ll),change=w@(vv-ll)))
     raw[f'{key}_{g}']=vote[:max(z.max(),tgt.max())+1].tolist()
  print(g,flush=True)
 savejson(work/'shift.json',raw);save('calibration',res)
 for k,rr in by(res,lambda q:(q['base'],q['type'],q['pen'])).items():
  print(*k,*[round(100*sum(q['change']for q in rr if q['cfg']==c)/sum(q['parent']for q in rr if q['cfg']==c),2)for c in (0,1)])
if __name__=='__main__':checks()
