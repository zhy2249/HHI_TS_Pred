from metrics import *
def overview(s):
 d=line(s);m=by(d,lambda q:q[1])
 print('phase',s,len(m))
 for name,items in m.items():
  res=[]
  for c in ('LB','RA'):
   a=[d[q] for q in items if panel[q[0]]['cfg']==c];z=[y['gain']for y in a]
   res.extend([round(mean(z),5),sum(t>0 for t in z),round(min(z),4)])
  print(name,*res)
 for i in ['H16','B8','L4']:
  row=[d[k] for k in m[i]]
  means=[mean(v['gain']for v in row),mean(v['other']for v in row)]
  print(i,[round(r,3)for r in means],[(t,round(mean(d[k]['gain']for k in items),4))for t,items in by(m[i],lambda x:panel[x[0]]['seq']).items()])
  print(' '.join(str(round(mean(r['N0'+str(n)]for r in row),4))for n in range(1,10)))
if __name__=='__main__':overview(sys.argv[1])

