from project15 import *
def run(spec,key='readfit'):
 for name,items in by(spec,lambda x:x['model']).items():
  print(key,name,len(items),flush=True)
  subprocess.run([work15/'fold15',key+name,name,*[x['tag']for x in items]],check=True)
def score(spec,key='readfit'):
 cost={(x['i'],x['parent']):x for x in tab15('first')if x['mode']=='orig'}
 out=[]
 for name,items in by(spec,lambda x:x['model']).items():
  rows=tab15(key+name);src={v['i']:v for v in tab15(name+'_select')}
  assert len(rows)==25*len(items)
  for z in rows:
   i=z['i'];v=co[i];p=cost[i,'PrismS'];h=cost[i,'PrismH'];den=int(v['bits'])/100.
   assert v['part']=='select'and src[i]['hash']==z['basehash']
   r=next(c for c in items if c['tag']==z['tag'])
   out.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],**r,base=(float(z['base'])-float(p['bits']))/den,delta=(float(z['bits'])-float(z['base']))/den,vsS=(float(z['bits'])-float(p['bits']))/den,vsH=(float(z['bits'])-float(h['bits']))/den,ep=(float(z['ep'])-float(p['ep']))/den))
 result=report(out,['base','delta','vsS','vsH','ep'],list(spec[0]))
 save15(key+'_points',out);save15(key+'_avg',result)
 for (model,tag),v in by(result,lambda r:(r['model'],r['tag'])).items():print(tag,*[round(a['vsS'],6)for a in v],*[round(a['ep'],6)for a in v])
if __name__=='__main__':
 s=tab15('spec_'+sys.argv[1]);k=sys.argv[2]
 if len(sys.argv)==3:run(s,k)
 score(s,k)
