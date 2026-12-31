from wdata import *
def calc(i):
 b=WBank(i);L=b.L;t=b.id;u=b.u;v=b.v;k=b.K
 s=b.s;ref=(b.F<=0);w=b.j0
 out1=[]
 for label,base in [('source',w),('rerank',b.choose(np.where(ref,0,1e20))[1])]:
  end=b.s[base][t]
  for tag,ok in [('open',np.ones(len(s),bool)),('tie',s==end),('fixK',(s==end)&(k==k[base][t])),('fixL',(s==end)&(L==L[base][t])),('fixKL',(s==end)&(L==L[base][t])&(k==k[base][t]))]:
   a,q=b.choose(np.where(ref&ok,0.,1.e30))
   idx=(L>=32)&((s<2)|((v-u)%4!=0));m=np.where(s%2,3,1)
   usable=(ref|(idx&(b.F==m)))&ok
   c,z=b.choose(np.where(usable,idx.astype('i4'),1e30));upper=b.min(np.where(ok&(ref|((L>=32)&((b.F==1)|(b.F==3)))),b.J,1.e30))
   gain=a-c
   out1.append(dict(i=i,ref=label,tag=tag,price=b.pc(gain),net24=b.pc(gain)-2400/bits(i),free=b.pc(a-upper),search=b.pc(b.J[w]-a),positive=b.pc(gain.clip(min=0)),negative=b.pc(gain.clip(max=0)),charge=b.pc(idx[z]),first=b.pc(gain[b.fr[w]==0]),count=b.pc(gain[k[z]!=k[q]]),moved=b.pc(gain[L[z]!=L[q]]),changes=int(sum(k[z]!=k[q])),cross=int(sum((L[z]!=L[q])&(k[z]==k[q])))))
 return out1
if __name__=='__main__':
 t=list(map(calc,range(4)));write('anchor',sum(t,[]))
 for r in zip(*t):print(r[0]['ref'],r[0]['tag'],np.mean([[a[k]for k in 'price free search charge count moved'.split()]for a in r],0).round(5))
