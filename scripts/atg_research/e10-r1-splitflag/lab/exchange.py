from models import *
def swaps():
 deck=refs()
 for i in range(52):
  for j in range(52,82):deck.append(arm(len(deck)+1,'S'+names[i]+'-'+names[j],ci-{j}|{i}))
 f=meta/'swaps.list';emit(deck,f)
 run([root/'bin/exchange',root/'work/bvi_aligned.bin',f,root/'work/swaps.bin'],root/'log','measure_swap')
 V=get('bvi');n=np.array([int(x['used'])for x in V]);a=np.fromfile(root/'work/swaps.bin',dtype='f8').reshape(137,-1)/n[:,None]*1e6
 data={};parts=[]
 for g in ['pick','check']:
  for c in ['LB','RA']:
   k=g+'_'+c;s=[int(q['ordinal'])for q in V if q['phase']==g and q['cfg']==c]
   data[k]=a[s].mean(0);data[k+'_count']=(a[s]<0).sum(0)
   data[k+'_pooled']=np.average(a[s],axis=0,weights=n[s]);data[k+'_sqrt']=np.average(a[s],axis=0,weights=n[s]**.5)
   if g=='pick':
    for r in range(3):
     p0=[j for j in s if int(V[j]['seq'])%3==r]
     if p0:parts.append(np.average(a[p0],axis=0,weights=n[p0]**.5))
 data['avg']=(data['pick_LB_sqrt']+data['pick_RA_sqrt'])/2;data['risk']=np.amax(parts,axis=0)
 data['worst']=np.maximum(data['pick_LB_sqrt'],data['pick_RA_sqrt']);data['robust']=.4*data['avg']+.4*data['worst']+.2*data['risk']
 out=[dict(enter=q['added'],drop=q['removed'],trail=q['trail'],**{k:float(v[t])for k,v in data.items()})for t,q in enumerate(deck[3:])]
 write(tables/'swaps.csv',out)
 for group in ['A','B','lite']:
  sub=sorted([t for t in out if (t['enter'].startswith(group) or group=='lite' and t['enter'].startswith('B')and not t['trail'])],key=lambda t:t['robust'])
  print(group,len(sub),'both',sum(r['worst']<0 for r in sub),'all',sum(r['worst']<0 and max(r['check_LB_sqrt'],r['check_RA_sqrt'])<0 for r in sub))
  for t in sub[:5]:print(t['enter'],t['drop'],*[round(t[k])for k in ('pick_LB_sqrt','pick_RA_sqrt','risk','check_LB_sqrt','check_RA_sqrt')])
if __name__=='__main__':swaps()
