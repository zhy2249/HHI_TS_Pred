from five import *
def calc(tag):
 a=take(tag);ls=[]
 for (i,k),x in by(a,lambda q:(q['i'],q['key'])).items():
  s=co[i];den=float(s['bits'])
  u=lambda lo,hi:100.*sum(float(r['saved'])for r in x if lo<=int(r['type'])<=hi)/den
  row=dict(i=i,cfg=s['cfg'],seq=s['seq'],key=k,description=x[0]['description'],sig=u(0,0),levels=u(1,5),absolute=u(0,5),early=u(6,6),late=u(7,7),sign=u(6,7),total=u(0,7))
  ls.append(row)
 export(tag+'_points',ls)
 v=report(ls,['sig','levels','absolute','early','late','sign','total'],['key','description'])
 export(tag+'_detail',v)
 for key,t in by(v,lambda x:x['key']).items():print(key,*[f"{z['absolute']:+.5f} {z['sign']:+.5f}"for z in t])
if __name__=='__main__':calc(sys.argv[1])
