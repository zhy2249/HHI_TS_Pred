from fourteen import *
d={0:'PrismS',256:'567-row',128:'Axis8',1:'write',4:'online',8:'bank',16:'route',32:'center',64:'spatial',1024:'node',4096:'move',3:'core',5:'write+online',252:'read+write only',253:'read only',1199:'path only'}
def study():
 a=tab14('drop')
 seen={(v['i'],v['label']):v for v in tab13('verified_select')}
 point=[];cost=[]
 for i,r in by(a,lambda x:x['i']).items():
  assert co[i]['part']=='select'
  y=by(r,lambda x:int(x['off']))
  assert set(y)==set(d),(set(y),set(d))
  for tag in (0,128):
   s=seen[i,d[tag]]
   assert s['digest']==y[tag][0]['hash']and abs(float(s['cost'])-float(y[tag][0]['bits']))<.00001
  def val(k,key):return float(y[k][0][key])
  def timing(k):return median(float(z['secs'])*1.e9/int(z['n'])for z in y[k]if int(z['cycle']))
  v=co[i];scale=100/int(v['bits']);p=val(0,'bits')
  for tag,g in y.items():
   assert len({z['hash']for z in g})==1 and len(g)in (1,5)
   q=dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],mask=tag,drop=d[tag])
   delta=(val(tag,'bits')-p)*scale;ep=(val(tag,'ep')-val(0,'ep'))*scale
   point.append(dict(**q,loss=delta,ep=ep,reg=delta-ep,net=(val(256,'bits')-val(tag,'bits'))*scale))
   if len(g)==5:
    c=timing(tag);ref=timing(0);raw=timing(256)
    cost.append(dict(**q,ns=c,ns_ref=ref,msaving=ref-c,percent=100*(ref-c)/(ref-raw)))
 score=report(point,['loss','ep','reg','net'],['mask','drop'])
 save14('cost_points',cost);save14('nominal_points',point);save14('nominal',score)
 cpu=report(cost,['ns','ns_ref','msaving','percent'],['mask','drop']);save14('times',cpu)
 assert len(point)==400 and len(cost)==128
 for tag,key in d.items():
  def show(table,col,n):return ' '.join(f"{a[col]:.{n}f}"for a in table if a['mask']==tag)
  print(tag,key,show(score,'loss',5),show(cpu,'ns',2),show(cpu,'percent',1))
if __name__=='__main__':study()
