from encode_model import *
def ref():
 scores={}
 for (g,j),(b,m,w) in T.items():
  if g not in core:continue
  step0=functools.reduce(math.gcd,[k-min(w)for k in w])or 1;assert 1<<lg(step0)==step0
  key=next(k for k,v in SP.items()if v['levels']==64 and v['kind']==0)
  nbit=8 if g in [7,6] else 4
  off=min(w)+(1<<(nbit-1))*step0
  code=[(v-off)//step0 for v in w]
  assert all(-(1<<(nbit-1))<=q<1<<(nbit-1)for q in code)
  scores[g,j]=rules(g,j,key,off,lg(step0),nbit,code)
 savejson(models/'tI_F8.json',list(scores.values()))
 return scores
def occupancy(name):
 a=pointer(models/(name+'.json'));co0=co.Counter()
 for v in a:
  s=SP[v['k']];n=s['levels'];tag=('fixed'if n==1 else 'vote'if n==2 else ['select','parity','count'][s['kind']])
  co0[tag]+=1;co0['slots']+=int(n>2);co0['test']+=s['support'].bit_count();co0['ops']+=s['ops']+bool(s['count'])+bool(s['flip'])
  co0['cells']+=n if n>2 else 0;co0['rb']+=len(v['v'])*v['bits']/8 if n>2 else (1 if n==2 else 0)
 return dict(name=name,**{k:co0[k]for k in 'fixed vote select parity count slots test ops cells rb'.split()})
def trade():
 ref();names=['tI_F8']
 for l0 in (meta/'trade').read_text().splitlines():
  tag=l0.split()[0]
  for b in ['6','24','dense']:
   emit(tag,b);names.append(tag+'_'+b)
 rates(names,'price');show('price')
 a=[occupancy(n)for n in names+[f'{q}_18'for q in ['A4','L4','I4','C4','C3','C5','B12','B24','D12','D24']]]
 save('price_pre',a)
if __name__=='__main__':trade()
