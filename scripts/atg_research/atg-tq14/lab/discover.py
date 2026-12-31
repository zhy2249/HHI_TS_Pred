from ledger import *
def one(i):
 b=Panel(i);s=b.same&b.local&(b.f<=3);dr=(b.R[b.off][b.owner]-b.R)/32768.;dd=(b.D[b.off][b.owner]-b.D)/b.lam[b.owner];z0=b.choose(s);base=b.J[z0]
 rows=[]
 x,o,L,w,d,p,I,ty,n=inp(i);u,e,j=coords(L)
 for name,k in dict(any=b.mask&(b.f<=3),same=s,stable=s&b.fixed,tail=s&~b.fixed,drop=s&b.minus,pureDrop=s&b.minus&(b.H==b.M),add=s&b.plus,move=s&b.exchange,pair=s&(b.M<=2),short=s&(b.M<=3)&(b.high-b.low<=4)).items():
  for part,score in [('drop',dr),('add',dd)]:
   ind=b.choose(k,score)
   h=score[ind]
   r0=dict(i=i,kind=name,action=part,base=b.pc(base),expose=b.pc(h),pos=b.pc(h*(b.H[ind]>0)),last=b.pc(h*(~b.fixed[ind])),high=b.pc(h*(b.dk[ind]>0)),low=b.pc(h*(b.dk[ind]<0)),non=b.pc(h*(b.M[ind]==1)),two=b.pc(h*(b.M[ind]==2)))
   for fee in [1,2,3,4,5,6,7,8,10,12,16]:
    r0['p'+str(fee)]=b.pc(np.maximum(0,h-fee-base))
   rows.append(r0)
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3)as e:R=list(e.map(one,range(4)))
 write('bound_preview',sum(R,[]))
 for l in zip(*R):
  print(l[0]['kind'],l[0]['action'],np.round(np.mean([[r[k]for k in ['expose','last','non','two','p4','p8','p12']]for r in l],0),3))
