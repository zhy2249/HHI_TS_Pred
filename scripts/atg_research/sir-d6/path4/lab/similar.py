from four import *
def fit():
 merge=lambda z:(z['range'],z['task'],z['key'])
 data=take("similar_train")
 pars=[]
 for k,b in by(data,merge).items():
  d=lambda n:sum(float(z[n]) for z in b)
  G=d('G');H=d('H')
  scale=max(-1.5,min(1.5,G/(H+12)))
  pars.append(dict(zip(('range','task','key'),k),s=scale,G=G,H=H))
 export('elastic',pars)
 scales={merge(q):q['s']for q in pars};r=take('similar_select')
 q=[]
 for z in r:
  t=co[z['i']];s=scales[merge(z)]
  q.append(dict(i=z['i'],cfg=t['cfg'],seq=t['seq'],span=z['range'],key=z['key'],task=z['task'],scale=s,score=(float(z['G'])*s-.5*s*s*float(z['H']))*100/int(t['bits'])/.69314718056))
 roll=report(q,['score','scale'],['span','key','task'])
 export('elastic_gain',roll)
 for cfg in ['LB','RA']:
  sub=[z for z in roll if z['cfg']==cfg]
  print(cfg)
  for t,rows in by(sub,lambda z:z['task']).items():
   print(t,*[f"{r['key']}/{r['span']} {r['score']:+.5f} {r['scale']:+.2f}"for r in sorted(rows,key=lambda x:-x['score'])[:3]])
if __name__=='__main__':fit()
