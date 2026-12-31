from four import *
def score(key,part):
 x=take(key+"_"+part);out=[]
 for z in x:
  m=co[z['i']];assert m['part']==part
  r=dict(i=z['i'],seq=m['seq'],cfg=m['cfg'],qp=m['qp'],label=z['label'],frames=m['frames'],bits=m['bits']);den=100/int(m['bits'])
  n=sum(int(z['n'+str(j)])for j in range(4))
  assert abs(float(z['gain'])-sum(float(z['bin'+str(j)])for j in range(4)))<1.e-5
  r.update(gain=float(z['gain'])*den,total=sum(float(z['all'+str(j)])for j in range(4))*den,start=float(z['start'])*den,pct=100*float(z['changed'])/max(1,n))
  for j in range(4):r['r'+str(j)]=float(z['bin'+str(j)])*den
  out.append(r)
 export(key+'_'+part+'_points',out)
 roll=report(out,['gain','total','start','pct','r0','r1','r2','r3'],['label'])
 for u in roll:
  v=[a['gain']for a in out if u['cfg']==a['cfg'] and u['label']==a['label']]
  u.update(wins=sum(q>0 for q in v),worst=min(v),best=max(v))
 export(key+'_'+part+'_roll',roll)
 print(part)
 for k,g in by(roll,lambda u:u['label']).items():
  print(k,*[f"{a['cfg']} {a['gain']:.5f}({a['wins']})"for a in g])
if __name__=='__main__':score(sys.argv[1],sys.argv[2])
