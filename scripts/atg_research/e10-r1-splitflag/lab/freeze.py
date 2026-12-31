from models import *
native0={r['id']:r for r in fd('all_catalog')}
scopes=['SF','N1','Six','Full','X7','X3']
parents=['N1.1-C','N1-C','C-六项','C-完整','X7','X3']
def design():
 source=idx(get('bvi_screen'),'id');result=[];combos=[];alias={}
 def add(short,m,role='replace',scope=0,orig='',screen=0):
  f=(frozenset(m),scope,orig=='N1.1-B')
  if f in alias:return alias[f]
  i=len(result)+1;sig=native0[orig]['sps']if orig else f'0x{0xB700+i:04X}'
  z=arm(i,short,m,scope,role,2 if orig=='N1.1-B'else 1 if orig=='N1.1-A'else 3 if orig else 0)
  result.append(dict(**z,sps=sig,origin=orig,screen=screen,scope_name=scopes[scope],parent='C' if scope==0 else scopes[scope]+'-C'))
  alias[f]=short;return short
 for a,g,h in [('A',ai,'N1.1-A'),('B',bi,'N1.1-B'),('C',ci,'N1.1-C')]:add(a,g,'original',orig=h)
 for scope0 in range(1,6):add(scopes[scope0]+'-C',ci,'original',scope0,parents[scope0])
 def take(k):return fixed(source[str(k),]['keys'])
 primary={'T1':84,'T2':69,'T3':101,'T4':116,'T5':144,'T6':20,'T7':22,'T8':36,'T9':52,'T10':68,'T11':7,'T12':131,'T13':109,'T14':90,'T15':115,'T16':54}
 for key,k in primary.items():add(key,take(k),'replace',screen=k)
 for k in get('swaps'):
  if float(k['worst'])<0 or (k['enter'],k['drop'])in [('A17','C15'),('A17','C24'),('B24','C15')]:
   add(k['enter']+'-'+k['drop'],(ci-fixed(k['drop']))|fixed(k['enter']),'single')
 add('B-map',bi,'mapping',scope=0)
 add('B-base',set(range(20,36)),'subset')
 for key in ['T1','T2','T3','T4','T5','T6','T7','T8','T9','T10','T11','T12','T13','T14','T15','T16']:
  m=take(primary[key]);v=[m&g for g in (ai,bi,ci)];z=dict(name=key)
  for l in ('A','B','C','AB','AC','BC','ABC'):
   part=set().union(*(v['ABC'.index(s)]for s in l))
   z[l]=add(key+'-'+l,part,'block')if part else 'Current'
  combos.append(z)
 for key in ['T1','T2','T3','T4','T5','T6','T7','T8','T9','T10','T11','T12','T13','T14','T15','T16']:
  for o in (1,2,3,4,5):add(scopes[o]+'-'+key,take(primary[key]),'integrate',o,screen=primary[key])
 assert len(set(x['sps']for x in result))==len(result)<256
 assert all(x['n']<=30 or x['short'] in ('B','B-map') for x in result)
 write(tables/'families_ablation.csv',combos)
 write(tables/'plan.csv',result);emit([arm(65535,'Current',set())]+result,meta/'final.list')
 print(len(result),sha(tables/'plan.csv'))
if __name__=='__main__':design()
