from ledger import *
def analyze(i):
 b=Panel(i);x,orig,l,w,d,p,I,ty,n=inp(i);u,e,j=coords(l);cum=np.r_[0,np.cumsum(orig!=0)];t=b.t[b.owner]
 droplet=b.same&(b.f<=3)&(b.H==b.M)&b.minus
 cp=cum[e[t]+1]-cum[e[t]-l[t]+np.minimum(l[t],b.L)+1]
 flags=droplet&(cp==b.M)
 dr=(b.R[b.off][b.owner]-b.R)/32768.
 top=[]
 for what,f in [('cg',flags&b.local),('full',flags),('keep',droplet&b.local&b.fixed&((b.M==1)|(b.M==2)))]:
  select=b.choose(f,dr)
  for v in np.where(dr[select]>0)[0]:
   z=select[v];t0=b.t[v];co=orig[e[t0]-l[t0]:e[t0]+1]
   js=np.where(co[b.L[z]+1:]!=0)[0]+b.L[z]+1 if what!='keep' else np.unique([b.low[z],b.high[z]])
   m=co[js];assert np.all(m!=0) and len(m)==b.H[z]
   assert np.sum(abs(m)*(js%2==0))%2==np.sum(abs(m)*(js%2==1))%2==0
   top.append(dict(i=i,what=what,entry=int(v),t=int(t0),p=int(p[t0]),label=int(ty[t0]),w=b.meta[v,4],L=int(l[t0]),end=b.L[z],K=len(m),root=b.K[z],weight=b.w[v],gain=dr[z],rd=b.J[z],size=int(n[t0]),pos='.'.join(str(j)for j in js),mag='.'.join(str(a)for a in m)))
 return top
if __name__=='__main__':
 with ProcessPoolExecutor(3)as e:rows=list(e.map(analyze,range(4)))
 write('struct',sum(rows,[]))
 for tag in ['cg','full','keep']:
  for i,rr in enumerate(rows):
   v=[r for r in rr if r['what']==tag]
   print(tag,i,len(v),np.round([pct(i,sum(r['weight']*r['gain']for r in v if r['K']==n))for n in range(1,11)],3),round(pct(i,sum(r['weight']*r['gain']for r in v)),4))
 print(sorted([v for x in rows for v in x if v['what']=='cg'],key=lambda r:-r['gain'])[:1])
