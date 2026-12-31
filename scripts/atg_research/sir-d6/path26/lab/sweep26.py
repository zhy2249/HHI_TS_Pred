from project26 import *
def generate():
 tr=stats();dev=stats('select')
 meta=tab26('choices');r=np.fromfile(work26/'region.f64','<f8').reshape(len(meta),16,16)
 rows=[];bank=[]
 for n in (8,12,14):
  for kind,usegroups in [('rotate',0),('rotate',1),('axes',0)]:
   K=np.zeros((7,16,16));Z=np.zeros_like(K);B=np.zeros((49,4));seen=set()
   for g in ([0,2,3,4,5,6]if usegroups else [-1]):
    m=Model(tr,dev,0,g,4)
    name,=[q for q in meta if q['g']==str(g)and q['n']==str(n)and q['layer']=='0'and q['kind']==kind]
    p=r[int(name['id'])];basis=np.linalg.svd(p)[0][:,:n]
    P=basis@basis.T
    K[m.groups]=p.T;Z[m.groups]=P
    assert not seen.intersection(m.ix);seen.update(m.ix)
    B[m.ix]=m.V@(eye-p.ravel())
   assert seen==set(np.flatnonzero(tr[-1].sum(axis=0)[:,0]))
   data=np.concatenate([K.ravel(),Z.ravel(),(B*2**18/math.log(2)).ravel()]).astype('<f4')
   rows.append(dict(model=len(rows),width=n,kind=kind,groups=usegroups));bank.append(data)
 save26('plan',rows)
 with (work26/'sweep.f32').open('wb')as f:f.write(np.vstack(bank).tobytes());f.flush();os.fsync(f.fileno())
 s=(lab24/'joined24.hpp').read_text().replace('namespace joined24{','namespace sweep26{').replace('common24','sweepCommon')
 s=s.replace(' int pathScore=0;', ''' const field26::Planned*spec=nullptr;int style=0;
 int pathScore=0;''')
 s=s.replace('  int exact=_mm_cvtsi128_si32(a);', '''  int exact=_mm_cvtsi128_si32(a);
  if(spec){
   int g=span25::coarse(tag);
   auto u=field26::transform(spec->K[g],d);
   auto p2=_mm256_madd_epi16(x,u);
   if(style&4)ss=p2;
   const float*prime=spec->B[tag];
   float bias=role==37?prime[0]:prime[0]+(int(e.u)-255.5f)*(prime[1]/256)+float(amount)*(prime[2]/64)+float(secondary)*(prime[3]/64);
   exact=field26::total(p2)+int(lrintf(bias));
  }''')
 s=s.replace('  Base::commit(y);','''  Base::commit(y);
  if(this->spec&&(this->style&3)&&!writing&&!hist.ongoing){
   auto v=_mm256_loadu_si256((const __m256i*)this->state.h);
   __m256i f=(this->style&2)?this->feed:_mm256_setzero_si256();
   auto p=field26::transform(this->spec->Z[span25::coarse(t)],_mm256_adds_epi16(f,v));
   _mm256_storeu_si256((__m256i*)this->state.h,_mm256_subs_epi16(p,f));
  }''')
 put(lab26/'sweep26.hpp',s)
def review(key='sweep'):
 a=tab26(key);rows=[]
 groups={r['model']:r for r in tab26('plan')}
 baseline={v['i']:v for v in tab25('sample_select')}
 for i,x in by(a,lambda z:z['i']).items():
  z=co[i]; assert z['part']=='select'and x[0]['model']=='-1' and x[0]['digest']==baseline[i]['digest']
  for q in x[1:]:
   loss=lambda k:100*(float(q[k])-float(x[0][k]))/int(z['bits'])
   rows.append(dict(i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],**groups[q['model']],style=q['style'],payload=loss('payload'),cost=loss('cost'),first=loss('first'),rest=loss('cost')-loss('first'),**{f'g{k}':loss(f'g{k}') for k in (0,1,2,3,4,5,6)}))
 v=report(rows,'payload cost first rest g0 g1 g2 g3 g4 g5 g6'.split(),['model','width','kind','groups','style'])
 save26(key+'_by',rows);save26(key+'_summary',v)
 for t,z in by(v,lambda r:(r['model'],r['style'])).items():print(*t,*[round(u['payload'],4)for u in z])
if __name__=='__main__':
 if len(sys.argv)==1:generate()
 else:review(sys.argv[1])
