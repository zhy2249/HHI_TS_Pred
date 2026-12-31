from common import *
def calc():
 rows=take('scan')
 k=['lastX/Y','sec','group','sig','gt1','gt2']
 pts=[]
 for (id,anchor,b,name),r in by(rows,lambda x:(x['i'],x['anchor'],x['by'],x['feature'])).items():
  md=co[id];assert len(r)==6 and md['part']=='select'
  data=dict(i=id,cfg=md['cfg'],seq=md['seq'],anchor=anchor,by=b,key=name)
  for rr in r:data[k[int(rr['kind'])]]=100*float(rr['gain'])/int(md['bits'])
  data['total']=sum(data[h]for h in k);pts.append(data)
 summary=report(pts,k+['total'],['anchor','by','key'])
 export('fields',summary)
 for anchor in ('0','1'):
  for b in ('0','1'):
   for h in ('total','lastX/Y','sig','gt1'):
    z=by([x for x in summary if x['anchor']==anchor and x['by']==b],lambda q:q['key'])
    best=sorted(z,key=lambda key:-mean(a[h]for a in z[key]))[:4]
    print(anchor,b,h,' '.join(f"{name}: "+'/'.join(f"{v[h]:.4f}"for v in z[name])for name in best))
 info=[]
 for (part,flag),data in by(take('hazards'),lambda a:(co[a['i']]['part'],a['key'])).items():
  n=sum(int(z['ct'])for z in data)
  info.append(dict(part=part,forced=int(flag)//100,left=int(flag)%100,n=n,**{k:sum(float(z[k])for z in data)/n for k in ['ones','pred','old','mod','charge']}))
 export('rates',info)
 for item in sorted(info,key=lambda x:(x['part'],x['forced'],x['left'])):
  if item['part']=='select'and item['left']in [1,2,3,4,6,8,12,16]:print(item['forced'],item['left'],item['n'],*[round(item[k],4)for k in ('ones','pred','old')])
if __name__=='__main__':calc()
