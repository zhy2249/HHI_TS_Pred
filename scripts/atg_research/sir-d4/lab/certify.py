from metrics import *
def run():
 prod=idx(get('develop')+get('audit'),'model','cid','role')
 cost=co.defaultdict(list)
 names={'D8':'OneScale','S4':'Sparse','P4':'LiteOnly'}
 for tab in ['recheck','small_check']:
  for x in get(tab):
   nm=x.get('model','P4');m=names.get(nm,nm);r=prod[m,x['cid'],x['role']]
   assert int(r['n'])==int(x.get('events',x.get('n')))and int(x.get('changed',x.get('different')))==int(r['changed'])
   assert float(r['old'])==float(x['old']) and float(r['cost'])==float(x['cost'])
   cost[nm,panel[int(x['cid'])]['split']].append((int(r['n']),int(r['changed'])))
 cs=[]
 for (nm,s),li in cost.items():
  assert len(li)==37*(24 if s=='audit'else 40)
  cs.append(dict(model=nm,scope=s,checks=len(li),n=sum(v[0]for v in li),changed=sum(v[1]for v in li),delta=0))
 save('checked_models',cs)
 images=idx(get('images'),'mode','fold')
 c=idx(get('ram'),'model');areas=idx(get('gates'),'mode','id')
 small0=idx(get('small_check'),'cid','role')
 d=idx(get('overall'),'model','scope','cfg')
 out=[]
 for nm in ['B8','H16','D8','L4','S4','P4']:
  for cfg in ['LB','RA']:
   ll=0;sp=0;dy=0;calls=0;Ns=0;over=0
   for p0 in panel:
    if p0['cfg']!=cfg or p0['split']!='audit':continue
    for j in range(37):
     r=prod[names.get(nm,nm),p0['cid'],str(j)]
     n=int(r['n']);Ns+=n
     if nm=='P4':
      x=small0[p0['cid'],str(j)];ss=0;dv=4;wr=int(x['commands']);peak=int(x['peak_writes'])
      vals=int(x['registers']);size=337;hx=0
     else:
      x=areas[nm,str(j)]
      ss=int(x['static']);dv=int(x['dynamic']);wr=int(x['updated']);v=images[nm,'9'];vals=int(v['values']);size=int(v['bytes']);peak=int(v['peak_writes']);hx=int(c[nm,]['history_bytes'])
     sp+=ss*n;dy+=dv*n;calls+=wr*n
     assert int(r['reads'])==n*(ss+dv)
   q=d['LiteOnly' if nm=='P4' else nm,'audit',cfg]
   out.append(dict(model=nm,cfg=cfg,bytes=size,values=vals,bank_bytes=vals*4,history=hx,state_bytes=vals*4+hx,state_low=(vals*17+7)//8,lookups=sp/Ns,read=dy/Ns,writes=calls/Ns,peak=peak,gain=q['gain'],new567=q['host_share'],n=Ns))
 save('resources',out)
 d=get('edges');sorted0=[]
 for cfg in ['LB','RA']:
  z=sorted([x for x in d if x['split']=='audit'and x['cfg']==cfg],key=lambda s:-float(s['drop']))
  sorted0+=[dict(rank=i+1,**r)for i,r in enumerate(z)]
 save('direction',sorted0)
 labels=['Base','B8','H16','L4','D8','S4','LiteOnly','OwnSame','CrossSame','Static','State','NoNamed','Prior','NoLag1']
 save('summary',[v for v in get('overall')if v['model']in labels and v['scope']in ['build','audit','LB7','RAC','pooled']])
 az=get('points');ac=idx(az,'cid','model');mm=idx(get('matched'),'case')
 ex=[]
 for s in panel:
  xx=ac[s['cid'],'B8'];pair=mm[s['case'],]
  ex.append(dict(case=s['case'],split=s['split'],seq=s['seq'],cfg=s['cfg'],start=s['start'],qp=s['qp'],frames=s['frames'],base=xx['base'],gain=xx['gain'],host_share=xx['host_share'],total=xx['total'],**{n:ac[s['cid'],k]['gain']for k,n in [('H16','high'),('L4','light'),('LiteOnly','mini')]},own=pair['within'],shared=pair['cross'],diff=pair['net']))
 save('short',ex)
 names2=['N01','N02','N03','N04','N05','N06','N07','N08','N09']
 for q in [r for r in get('overall') if r['scope']in ['audit','build']]:
  assert abs(sum(float(q[k])for k in names2)-float(q['gain']))<1e-9
  assert abs(float(q['gain'])+float(q['base'])-float(q['total']))<1e-9
 for nm in ('B8','L4','H16'):
  for o in [x for x in get('overall')if x['model']==nm and x['scope']in ['audit','build','pooled']]:
   vs=[float(r[{'L4':'reduced','H16':'high','B8':'increment'}[nm]])for r in get('epochs')if r['split']==o['scope']and r['cfg']==o['cfg']]
   assert abs(sum(vs)-float(o['gain']))<1e-8
 print('scores',len(prod),len(get('recheck'))+len(get('small_check')),sum(r['n']for r in cs))
if __name__=='__main__':run()
