from freeze import *
from itertools import product
H=np.array([[1-2*((j&i).bit_count()%2)for i in range(64)]for j in range(64)],np.int32)
def rank(mask):
 sub={0}
 for ii in mask:
  if ii not in sub:sub|={ii^k for k in sub}
 return len(sub).bit_length()-1
def inspect():
 hist=co.defaultdict(list)
 a0=SP
 mat=np.array([r['levels']for r in SP.values()])
 layers=[np.flatnonzero((mat==(1<<k))&(np.arange(len(mat))<2825))for k in range(1,7)]
 basis=[]
 for i in range(2825):
  spans={0}
  for k in SP[i]['words']:spans|={j^k for j in spans}
  basis.append([int(v in spans)for v in range(64)])
 basis=np.array(basis,float)
 assert list(map(len,layers))==[63,651,1395,651,63,1]
 info=[]
 for n in [old,'cX14','cY11']:
  bank=read_d2(n,core);sources=sorted(bank)
  coeff=np.array([bank[key] for key in sources])@H;assert ((coeff@H)==64*np.array([bank[key]for key in sources])).all()
  energy=coeff.astype(float)**2;energy[:,0]=0
  total=energy.sum(1);keep=energy@basis.T
  for j,(g,k) in enumerate(sources):
   z0=rank(np.flatnonzero(coeff[j]).tolist());arr=coeff[j]
   deg=np.array([a.bit_count() for a in range(64)])
   place=dict(model=n,group=g,slot=k,rank=z0,active=int(np.count_nonzero(arr[1:])),acenergy=total[j]/64**2)
   for order in (1,2,3):place['degree'+str(order)]=sum(energy[j][deg<=order])/max(1,total[j])
   for i,ix in enumerate(layers,1):
    best=max(keep[j,ix]);place['r'+str(i)]=best/max(1,total[j])
    if z0<=i:assert total[j]==best
   info.append(place)
 for k in (old,'cX14','cY11'):
  for family in ['N07','N02','joint']:
   rows=[r for r in info if r['model']==k and (family=='joint'or families[r['group']]==family)]
   denom=sum(r['acenergy']for r in rows)
   out=dict(model=k,part=family,tables=len(rows),all6=sum(r['rank']==6 for r in rows),under5=sum(r['rank']<5 for r in rows),terms=sum(r['active'] for r in rows))
   for i in ['degree1','degree2','degree3','r1','r2','r3','r4','r5','r6']:out[i]=100*sum(r['acenergy']*r[i] for r in rows)/denom
   hist[0].append(out)
 save('spectral',info);save('rank',hist[0])
def decoded_coeff():
 # Verify carried 6b truth table and teacher roles independently of the fitting solver.
 counts=0
 for tag in [old,'P1_6','F1_6','F2_6','C4_four','L4_four','I4_four','U4_6','U5_6','J2_6','J3_6']:
  for q in pointer(models/(tag+'.json')):
   y=direct(q);g=q['g'];j=q['j'];assert np.array_equal((H@(H@y))//64,y)
   if tag==old:assert np.array_equal(T[g,j][2],y)
   counts+=1
 print(counts)
if __name__=='__main__':inspect();decoded_coeff()

