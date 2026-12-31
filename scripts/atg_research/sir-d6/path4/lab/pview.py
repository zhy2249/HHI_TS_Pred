from four import *
def calc(tag):
 points=[]
 for (i,label),z in by(take(tag),lambda q:(q['i'],q['shape'])).items():
  b=co[i];den=float(b['bits'])
  n=sum(int(q['n'])for q in z)
  points.append(dict(i=i,shape=label,seq=b['seq'],cfg=b['cfg'],coverage=100*n/den,hits=100*sum(int(q['hit'])for q in z)/den,gain=100*sum(float(q['gain'])for q in z)/den,outside=100*sum(float(q['gain'])for q in z if q['inside']=='0')/den))
 export(tag+'_points',points)
 result=report(points,['coverage','hits','gain','outside'],['shape'])
 for v in result:
  r=[q for q in points if q['shape']==v['shape'] and q['cfg']==v['cfg']]
  v.update(success=v['hits']/max(v['coverage'],1.e-9),wins=sum(a['gain']>0 for a in r))
 export(tag+'_roll',result)
 for name,v in by(result,lambda q:q['shape']).items():print(name,*['%.4f/%.2f/%.3f'%(r['gain'],r['coverage'],r['success'])for r in v])
if __name__=='__main__':calc(sys.argv[1])
