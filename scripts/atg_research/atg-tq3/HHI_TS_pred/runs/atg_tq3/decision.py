from measured import *
import itertools,math
def decision():
 z=read(R/'impact.csv')
 groups=['intra','inter']
 methods=['off','R1','zero','one','half']
 t={(r['case'],r['rule'],r['part']):r for r in z}
 rows=[]
 for a,b in itertools.product(methods,repeat=2):
    out=dict(intra=a,inter=b)
    for i,k in enumerate(keys):
        out['L'+str(i)]=sum(float(t[k,c,g]['low'])for g,c in zip(groups,[a,b])if c!='off')
    out['min']=min(out['L'+str(i)]for i in range(4))
    out['mean']=sum(out['L'+str(i)]for i in range(4))/4
    rows.append(out)
 rows.sort(key=lambda r:-r['min']);save(R/'selection.csv',rows)
 print(*rows[:3],sep='\n')
 diag=[]
 for k in keys:
    z=read(R/'shadow'/k/'unique.csv')
    lookup={int(r['id']):int(r['ctu'])for r in z}
    flags=np.loadtxt(R/'cross'/k/'dual.csv',delimiter=',',dtype=int)
    ibc={(p,x,y):l for p,x,y,w,h,a,b,c,d,l in flags}
    items={j:h for j,h,b,l,c in match(k)}
    for group in ['interRoute','IBC','otherInter']:
      sub=[r for r in z if r['intra']=='0'and r['mode']=='4' and(group=='interRoute'or ibc[tuple(items[int(r['id'])][:3])]==int(group=='IBC'))]
      bits=int(cat[k]['bits'])
      rate=lambda p:sum(-float(v[p])for v in sub)
      n=len(sub)
      e=[-float(v['eq']) for v in sub]
      sparse=np.cumsum([0.]+sorted(e,reverse=True))-np.array([math.log2(math.comb(n,j))for j in range(n+1)])
      diag.append(dict(case=k,group=group,n=n,rawBits=rate('eqraw'),eqBits=rate('eq'),low=rate('hi'),high=rate('lo'),pct=100*rate('eq')/bits,
           priceFree=sum(max(a,0.)for a in e),positions=int(np.argmax(sparse)),optimistic=max(sparse),fixedFlags=sum(max(a,0.)for a in e)-n))
 save(R/'margins.csv',diag)
if __name__=='__main__':decision()
