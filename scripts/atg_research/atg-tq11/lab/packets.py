"""Numerical masses of observed paths only. No engine, streams or codec execution."""
from evaluate import *
def partition(i):
 d,q,rem,tu,opt,both,code=parse(i)
 aq=q['which'];idx=np.arange(len(aq));n=q['count']
 # Repeat the two axis thresholds in level order, both axes sharing a symbol when alive.
 nx=q['gx']+(q['maxX']>q['gx']);ny=q['gy']+(q['maxY']>q['gy'])
 sym=np.maximum(nx,ny);origin=np.cumsum(sym)-sym
 xrank=origin[aq]+q['t'];nA=int(sym.sum())
 run=d['n'].astype(int);offset=np.cumsum(run)-run;r=np.repeat(np.arange(len(run)),run)
 first=(d['edge']==0).astype(int);t=np.arange(len(r))-offset[r]+1-first[r]
 # The two lanes are ordered by support and top dose. Higher-dose suffixes are separate.
 head=np.r_[True,~both[:-1]];assert not both[-1] and np.all(head[both])
 original=1+first;front=(d['m']>0)*1+first;assert front.min()==1
 tail_len=run-front
 number=head*1+(tail_len+3)//4
 base_offset=nA+np.cumsum(number)-number
 raw=base_offset[r]
 ranks=np.where(t<2,raw-(~head[r]),raw+head[r]+(t-2)//4)
 # Dense check: forward symbol indices for head and immediate carry.
 x=np.r_[xrank,ranks];truth=np.r_[q['truth'],np.load(data/f'E{i}.npz')['truth']]
 k=np.bincount(x);assert k.min()==1 and k.max()<=4
 assert np.all((ranks>=nA)&(ranks<nA+number.sum()))
 # direct inverse of the seven local sparse words and ordinal tail on all sites
 m=d['m'].astype(int);q0=m.clip(0,2)
 a=np.where(opt)[0];c=code[a];rec=q0.copy()
 rec[a]=np.where(c==6,2,c//3)
 sec=a[c!=6]+1;rec[sec]=c[c!=6]%3
 back=rec+np.add.reduceat((truth[len(aq):]*(t>=2)),offset)
 assert np.array_equal(back,m)
 assert np.array_equal(np.add.reduceat(truth[:len(aq)]*(q['axis']==1),np.cumsum(n)-n),q['gx'])
 assert np.array_equal(np.add.reduceat(truth[:len(aq)]*(q['axis']==2),np.cumsum(n)-n),q['gy'])
 return d,q,x,k,truth,nA,run,tail_len
def calc(i):
 d,q,packet,k,truth,nA,N,tail=partition(i);total=len(packet);b=int(source()[i]['bits'])
 old=np.r_[q['r'],np.load(data/f'E{i}.npz')['pr']].astype('i4')
 w=lambda u:np.where(truth==1,2*u+1,1023-2*u).astype('i8')
 nt=len(k)
 base=10*total-np.log2(w(old)).sum()
 records=[];c=np.bincount(k,minlength=5)
 # readout spans one to four binary decisions. Multiplication is exact in uint64 here.
 for model in ['R0','R2','R4','R6']:
  pr=old if model=='R0'else np.load(cache/f'{model}_{i}.npz')['rows'].astype('i4')
  freq=np.ones(nt,'i8')
  np.multiply.at(freq,packet,w(pr))
  assert np.all((freq>0)&(freq<(1<<(10*k))))
  length=10*k-np.log2(freq)
  exact=length.sum();ref=(10-np.log2(w(pr))).sum()
  assert abs(exact-ref)<1.e-6
  # branch width rounding relative to continuous masses, R>=2^beta
  def penalty(beta):
   return float((-np.log1p(-np.exp2(length-beta))/np.log(2)).sum())
  records.append(dict(i=i,model=model,oldBins=total,packet=nt,n1=int(c[1]),n2=int(c[2]),n3=int(c[3]),n4=int(c[4]),tailSplit=int((tail>4).sum()),maxInfo=float(length.max()),ideal=exact,fee44=penalty(44),fee48=penalty(48),delta=base-exact,scale=100/b,after=100*(base-exact-24-penalty(48))/b,roundtrip=1))
 return records
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:z=sum(ex.map(calc,range(40)),[])
 write('mass',z)
 for group,ii in groups().items():
  y=[t for t in z if t['model']=='R4'and t['i']in ii]
  print(group,round(np.mean([t['after'] for t in y]),6),sum(t['oldBins']for t in y),sum(t['packet']for t in y),round(sum(t['fee48']for t in y),6),round(max(t['maxInfo']for t in y),3))
