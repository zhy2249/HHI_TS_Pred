from parts import *
def generate():
 z=[0]*677;x=[0]*677;heads=[];tables0=[];prec={0}
 source=[];sizes=[]
 for t in banks:
  if str(t)not in rd(meta/'frozen.json'):continue
  for u in alltrial(t):
   key=u['mode'];m=u['mask'];x[key]=len(heads)
   use=set();checks=total=0;st=0;nact=[];tp=0
   for j,b in u['b'].items():
    n=len(b['tables']);total+=n;st=max(st,n)
    prec.add(b['prec']);tp=b['prec']
    if m<=63:heads.append([len(tables0),n,b['num'],b['den'],b['prec']])
    nc=0
    for r in b['tables']:
     a=[w for w,c in r['tests']];c=[v for w,v in r['tests']]
     assert all(0<=v<462 for v in a)and all(0<=v<=65535 for v in c)
     nc+=sum(y!=65535 for y in c)
     use.update(i for i,v in r['tests']if v!=65535)
     if m<=63:tables0.append([a,c,r['weights']])
    nact.append(nc)
    checks+=nc
   # Keep the common observation path for all local arms. Only acquire temporal data actually scored.
   data=set(''.join(features[i]['source']for i in use))
   z[key]=63|(64 if data.intersection('VGXM')else 0)|(256 if data.intersection('XM')else 0)|(128 if 'R'in data else 0)
   sizes.append(dict(name=u['name'],mode=key,heads=len(u['b']),tables=total,max_tables=st,weight_B=64*total,address_B=24*total,odds_B=388 if not tp else (tp*6+1)*4,head_B=12*len(u['b']),model_B=88*total+12*len(u['b'])+(388 if not tp else (tp*6+1)*4),checks=checks,max_active=max(nact),observations=len(use),pixels=int(bool(z[key]&64)),labels=int(bool(z[key]&128)),motion=int(bool(z[key]&256))))
 assert len(prec)<=2
 pr=max(prec)
 def arr(x):return '{'+','.join(arr(v)if isinstance(v,(tuple,list))else str(v) for v in x)+'}'
 s='''// Generated NL4 read-only additive models. One address calculation per table.
namespace e10 {
const uint16_t acquisition[limit+1]='''+arr(z)+''';
namespace {
struct NL4Head { uint32_t first; uint16_t n,mul,div,precision; };
struct NL4Table { uint16_t index[6],ceiling[6]; int8_t value[64]; };
static_assert(sizeof(NL4Head)==12 && sizeof(NL4Table)==88,"NL4 layout");
constexpr unsigned nl4Ratio[]='''+arr([int(1048576*2**(k/pr)+.5) for k in range(-3*pr,3*pr+1)] if pr else [1048576])+''';
constexpr uint16_t nl4Index[limit+1]='''+arr(x)+''';
constexpr NL4Head nl4Heads[]={
'''+',\n'.join(map(arr,heads))+'''
};
constexpr NL4Table nl4Tables[]={
'''+',\n'.join(map(arr,tables0))+'''
};
}
}
'''
 write(tables/'size.csv',sizes);put(proj/'source/Lib/CommonLib/NL4Data.inl',s)
 log('published',len(sizes),len(heads),len(tables0),len(s))
if __name__=='__main__':generate()

