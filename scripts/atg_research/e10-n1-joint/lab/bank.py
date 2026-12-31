from data import *
def emit():
 z=np.maximum(*pos)
 assert min(z)>=0
 put(meta/'score.inc','static constexpr int pos[]={'+','.join(map(str,z))+'};\nstatic constexpr int16_t val[144][64]={\n'+',\n'.join('{'+','.join(map(str,row))+'}' for row in vals)+'\n};\n')
 put(meta/'bvi.lst',''.join(k+'\n'for k in W0))
def record(task,m,k=4):
 g=int(task!=0);a,b,c=banks0[g];assert m<=(a|b|c)
 b0,b1,b2,b3,bc=center(m)
 return dict(task=task,kind=k,n=len(m),a=len(m&a),b=len(m&b),c=len(m&c),bias0=(b2 if g else b0),bias1=(b3 if g else b1),biasC=bc,wbytes=32*(len(m)+len(m&a)),history=int(any(ntrail[i]for i in m)),keys=keystr(m))
def banklist(l,where):
 put(where,''.join(' '.join(map(str,[i,q['task'],q['kind'],q['bias0'],q['bias1'],q['biasC'],q['n'],*sorted(parse(q['keys']))]))+'\n'for i,q in enumerate(l)))
def test(l,tag):
 f=meta/(tag+'.list');dest=root/'work'/(tag+'.csv');banklist(l,f)
 run([root/'bin/cost',f,meta/'bvi.lst',dest],root,'score_'+tag)
 r=rows(dest);a=idx(r,'id','case')
 h=[next(i for i,x in enumerate(l)if int(x['task'])==j and int(x['kind'])==3)for j in range(4)]
 raw=[next(i for i,x in enumerate(l)if int(x['task'])==j and int(x['kind'])==0)for j in range(4)]
 bvi=get('corpus')
 for i,q in enumerate(l):
  t=q['task']
  for cfg in cfgs:
   for role,label in [('screen','fit'),('bvi_check','check')]:
    v=[m for m in bvi if m['phase']==role and m['cfg']==cfg]
    def avg(ref):
     num=den=0.
     for m in v:
      k=m['case'];e=math.sqrt(max(1024,int(m['events'])));num+=(float(a[str(i),k]['bits'])-float(a[str(ref),k]['bits']))/e;den+=int(m['events'])/e
     return 1e6*num/den
    q[label+cfg]=avg(h[t]);q[label+cfg+'_vsRaw']=avg(raw[t])
  risk=[q['fit'+c]*.67+q['check'+c]*.33 for c in cfgs]
  q['objective']=.35*sum(risk)+.30*max(risk)
  q['reads']=sum(int(a[str(i),k]['reads'])for k in W0)/max(1,sum(int(a[str(i),k]['n'])for k in W0))
  q['index']=i
 write(tables/(tag+'.csv'),l)
 return l
def local():
 c0=[];n0=[]
 for j in range(4):
  c0.append(dict(**record(j,set(),0),name='raw'))
  for q in get('independent_pool'):
   if int(q['task'])!=j:continue
   k=q['design'];m=parse(q['key'])
   c0.append(dict(**record(j,m,{'A':1,'B':2,'C':3}.get(k,4)),name=k))
 test(c0,'local')
 for j in range(4):
  ar=sorted([q for q in c0 if q['task']==j and q['n']>0],key=lambda q:q['objective'])
  for x in ar[:4]:print(j,x['index'],x['name'],x['n'],*[round(x[k])for k in ['fitLB','fitRA','checkLB','checkRA','objective']])
if __name__=='__main__':
 emit()
 if 'score'in sys.argv:local()
