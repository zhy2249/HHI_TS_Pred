from four import *
q=[]
for (i,key),w in by(take('rice_gain'),lambda z:(z['i'],z['key'])).items():
 s=co[i];n=float(s['bits'])
 cost=lambda k:100*sum(float(v[k]) for v in w)/n
 x=cost('prior')
 q.append(dict(i=i,cfg=s['cfg'],key=key,seq=s['seq'],current=cost('n'),baseline=x,extra=x-cost('price'),direct=x-cost('direct'),head=100*(float(w[1]['prior'])-float(w[1]['price']))/n))
export('rice_points',q)
tot=report(q,['current','baseline','extra','direct','head'],['key'])
for k,v in by(tot,lambda r:r['key']).items():
 print(k,*["%+.5f %+.5f"%(w['extra'],w['direct'])for w in v])
export('rice_roll',tot)
