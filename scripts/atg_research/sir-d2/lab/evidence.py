from image import *
import struct
names=['tI_F8','uH25_28','rH25_18','cY11','cX14']
def examples():
 import collections
 logs=[];res=[]
 samples=t/'fixture.csv'
 if not samples.exists():
  inp=[]
  for g in (0,10,13):
   count=sum(h==g for h,j in teacher)
   line=next(i for i in (meta/'v.txt').read_text().splitlines()if int(i.split()[0])==g)
   case_id=int(line.split()[1]);assert case_id==0
   with (work/('v%d.data'%g)).open('rb')as f:
    row=f.read(count+4);w,baseline=struct.unpack('<Hh',row[:4])
    inp.append(dict(case=cases0[case_id]['case'],group=g,task=w>>10,raw=w&511,truth=w>>9&1,s0=baseline,cells=' '.join(map(str,row[4:]))))
  save('fixture',inp)
 for u0 in get('fixture'):
  g,task,base,y,s0=(int(u0[k])for k in ['group','task','raw','truth','s0'])
  addr=list(map(int,u0['cells'].split()));ma=sum(1<<i for i,v in enumerate(addr) if v!=255)
  values={}
  for j,z in enumerate(addr):
   if z==255:continue
   for b in range(6):
    q=form[g,j,b];v=z>>b&1;assert values.setdefault(q,v)==v
  for name in names:
   (rd,code)=unpack(name)[g];i=next(l for l,x in enumerate(rd)if x[:2]==(task,ma));raw=rd[i][2];off=raw
   for j,(kind,k,queries,tbl,aux)in enumerate(code):
    if not k[i]:continue
    bits=[values[x]for x in queries];z=sum(a<<b for b,a in enumerate(bits))
    v=tbl[z]*k[i];raw+=v
    logs.append(dict(plan=name,group=g,order=j,role=task,mode=kind,bits_low_first=''.join(map(str,bits)),address=z,coefficient=k[i],value=tbl[z],delta=v,running=raw))
   if name=='tI_F8':assert raw==s0
   st0=max(0,min(384,raw+194))//4
   a,b=validrow[st0];x=(2*base+1)*a;v=(1023-2*base)*b
   row=(x<<9)//(x+v);p0=(row+.5)/512
   res.append(dict(plan=name,case=u0['case'],group=g,task=task,gate=ma,raw=base,truth=y,start=off,score=raw,step=st0,ratio_a=a,ratio_b=b,final=row,p1=p0,bits=-math.log2(p0 if y else 1-p0)))
 save('steps',logs);save('example',res)
def report():
 rows=[];eff=idx(get('efficiency'),'method','scope','sample','cfg')
 plan0=pointer(root/'freeze.json')['targets']
 stages={nm:(name if name!='exact'else'567')for name,nm in plan0.items()}
 layers=get('development')+get('dev8_summary')+get('dev9_summary')
 for x in layers:
  nm=x['name'];f0='core' if nm in one+prior_two else 'extension'
  for cfg,part in [('LB','LB7'),('RA','RAC')]:
   e=eff[nm,'full','both',cfg];p=eff[nm,'common',part,cfg]
   r=dict(method=nm,variant=stages.get(nm,'control'),stage=f0,cfg=cfg,dev_ret=x[cfg+'_ret'])
   for key in ['base508','parent','saving','retained','change','worst','best','better','kl','identical']:r[key]=e[key]
   for name in ['main','extra']:r[name]=eff[nm,'full',name,cfg]['saving']
   r.update(restricted=part,local_parent=p['old_active'],local=p['new_active'],local_ret=p['ret_active'],mixed=p['saving'])
   rows.append(r)
 assert len(rows)==2*len(one+two)
 save('scorecard',rows)
 opt=[];q0=idx(get('usage_task'),'plan','sample','cfg','id')
 for v in get('tasks'):
  nm=v['method'];scope=v['sample'];cfg=v['cfg'];tag=v['id']
  if (nm,scope,cfg,tag)not in q0:continue
  x=q0[nm,scope,cfg,tag]
  old=q0['tI_F8',scope,cfg,tag]
  opt.append(dict(**v,queries=x['query'],analytic=x['linear'],fixed=x['fixed'],local_B=x['local_B'],old_B=old['local_B'],old_checks=old['checks'],checks=x['checks'],old_reads=old['reads'],reads=x['reads'],slopes=x['slopes'],xor=x['xor']))
 save('branches',opt)
 # Equally weighted per complete four-QP sequence-window. Keep two extra positions with incomplete panels outside the aggregate.
 conf=[]
 for plan in names+['cY22','uH13_17','uP_17']:
  for cfg in ['LB','RA']:
   q=[x for x in get('estimates')if x['cfg']==cfg and x['method']==plan and x['scope']=='full' and x['window']in ['main','extra']]
   bytitle=by(q,lambda x:x['seq']);bt=by(q,lambda x:x['window']+x['seq']);assert len(q)==16
   for method,d in [('content',bytitle),('window',bt)]:
    for omit in ['all',*sorted(d)]:
     a=[mean(float(x['saving'])for x in v)for k,v in d.items()if k!=omit]
     b=[mean(float(x['parent'])for x in v)for k,v in d.items()if k!=omit]
     conf.append(dict(plan=plan,cfg=cfg,unit=method,omitted=omit if omit!='all'else'-',titles=len(a),saving=mean(a),parent=mean(b),retained=100*sum(a)/sum(b)))
 save('sensitivity',conf)
if __name__=='__main__':examples();report()
