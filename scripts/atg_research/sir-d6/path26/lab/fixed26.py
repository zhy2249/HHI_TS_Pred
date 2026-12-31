from dataset26 import *
def produce():
 a,c=dataset('train')
 rows=[];tables=[]
 for kind in ('h','x','d'):
  q=a['q'].astype(float);p=(q+.5)/512;p[q==512]=.5
  u=1024*p*(1-p)*(c[a['src']].sum(1)/2)
  th=a['feed']+a['history']
  base=th if kind=='d'else a['d']
  src=a['history']if kind=='h'else (a['d']if kind=='d'else th)
  levels=list(range(4,12))
  info=[];codes=[]
  for j in range(16):
   v=src[:,j].astype(int);lo=int(v.min());hi=int(v.max())
   hist=np.bincount(v-lo,weights=base[:,j].astype(float)**2*u)
   weight=np.bincount(v-lo)
   z=np.arange(lo,hi+1)
   unit=math.log(2)/(1024*2*2**36)
   for r in levels:
    best=None;big=2**(r-1)
    for s in range(13):
     k=(z+(1<<s)//2)>>s
     bad=(k<-big)|(k>=big)
     e=z-(k.clip(-big,big-1)<<s)
     imp=np.dot(hist,e**2)*unit
     t=(imp,s,float(weight[bad].sum()/len(a)),max(abs(e)))
     if best is None or t[0]<best[0]:best=t
    rows.append(dict(kind=kind,bits=r,lane=j,quad=best[0],shift=best[1],clip=best[2],absolute=best[3]))
  for r in levels:
   v=[z for z in rows if z['kind']==kind and z['bits']==r]
   s=[w['shift']for w in v]
   tables.append(dict(kind=kind,bits=r,loss=sum(q['quad']for q in v),clip=np.mean([w['clip']for w in v]),lo=min(s),hi=max(s),scales=' '.join(map(str,s))))
 save26('lanes',rows);save26('scales',tables)
 f=work26/'scales.u8'
 with f.open('wb')as h:h.write(bytes(int(u) for r in tables for u in r['scales'].split()));h.flush();os.fsync(h.fileno())
def generate():
 s=(lab24/'joined24.hpp').read_text().replace('namespace joined24{','namespace low26{').replace('common24','lowC26')
 s=s.replace(' int pathScore=0;', '''int mode=0;
  quant26::Param ph,px,pd;
  int pathScore=0;''')
 s=s.replace('  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;', '''  if(mode&2)x=px.cast(x);
  if(mode&4)d=pd.cast(d);
  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;''')
 s=s.replace('  Base::commit(y);','''  Base::commit(y);
  if((this->mode&1)&&!writing&&!hist.ongoing){
   auto h=_mm256_loadu_si256((const __m256i*)this->state.h);
   auto v=this->ph.cast(h);
   _mm256_storeu_si256((__m256i*)this->state.h,v);
  }''')
 put(lab26/'low26.hpp',s)
def review():
 rows=[]
 for i,x in by(tab26('fixed'),lambda z:z['i']).items():
  z=co[i]; assert z['part']=='select' and x[0]['mode']=='0' and x[0]['digest']==next(r['digest']for r in tab25('sample_select')if r['i']==i)
  for q in x[1:]:
   loss=lambda k:100*(float(q[k])-float(x[0][k]))/int(z['bits'])
   rows.append(dict(i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],bits=q['bits'],mode=q['mode'],payload=loss('payload'),cost=loss('cost'),first=loss('first'),rest=loss('cost')-loss('first'),**{f'g{k}':loss(f'g{k}') for k in (0,1,2,3,4,5,6)}))
 v=report(rows,'payload cost first rest g0 g1 g2 g3 g4 g5 g6'.split(),['bits','mode'])
 save26('fixed_by',rows);save26('fixed_summary',v)
 for t,z in by(v,lambda r:(r['bits'],r['mode'])).items():print(*t,*[round(u['payload'],5)for u in z])
if __name__=='__main__':
 if len(sys.argv)==1:produce();generate()
 else:review()
