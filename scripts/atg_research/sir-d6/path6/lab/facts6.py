from six import *
candidates=('Drift16','Fold16')
def queue():
 out=[];fixed=[]
 for part in ('train','select'):
  h={q['i']:q['digest']for q in take('verify_'+part)if q['label']=='Drift16'}
  for z in take('queue_'+part):
   d=co[z['i']];assert d['regular']==z['regular']
   if z['delay']=='0':assert z['hash']==h[z['i']]and z['collision']=='0'
   z.update(part=part,seq=d['seq'],cfg=d['cfg'],gain=float(z['bits'])*100/int(d['bits']),conflict=100*int(z['collision'])/int(z['regular']))
   out.append(z)
  for z in take('sweep_'+part+'_summary'):
   if z['variant'] in ('C8_direct','C8_single','C8_byte','C8_delayed','C8_alternate','J1_pass','J2_pass','J3_pass','J4_pass','J3_direct','J4_direct','J34_direct'):
    fixed.append(dict(part=part,**{k:z[k] for k in 'variant cfg n clips gain change peak wins worst best'.split()}))
 export('queue_roll',report(out,['gain','conflict','spill'],['part','delay']))
 export('variants',fixed)
def bvi():
 rows=[]
 for part in ['train','select','check']:
  v=take('verify_'+part);d=by(v,lambda x:x['i'])
  for i,q in d.items():
   a,b=q;assert a['label']=='Drift16'and b['label']=='Fold16'
   assert a['active']==b['active']and a['raw']==b['raw']
   m=co[i];den=int(m['bits'])
   p=lambda x,y:100*(float(x)-float(y))/den
   gain=p(a['before'],a['cost']);fold=p(a['before'],b['before']);total=p(a['before'],b['cost'])
   rows.append(dict(part=part,i=i,seq=m['seq'],cfg=m['cfg'],qp=m['qp'],drift=gain,fold=fold,full=total,joint=total-fold-gain,write_cut=100*int(b['continuations'])/int(b['active']),implicit=100*int(b['implicit'])/int(b['positions']),escape=100*int(b['escapes'])/int(b['positions'])))
 export('ab_points',rows)
 z=report(rows,'drift fold full joint write_cut implicit escape'.split(),['part'])
 export('ab_roll',z)
 for q in z:print(q['part'],q['cfg'],*[round(q[k],5)for k in ('drift','fold','full','joint','write_cut')])
def stable():
 table=[]
 def add(src,cfg,name,ref,a):
  loo=[mean(v for i,v in a if i!=j)for j,_ in a]
  table.append(dict(sample=src,cfg=cfg,label=name,ref=ref,clips=len(a),avg=mean(v for _,v in a),min_loo=min(loo),max_loo=max(loo),win=sum(t<0 for _,t in a)))
 for c in ['LB','RA']:
  for label in candidates:
   for ref in ('Current','567','C8','A4'):
    add('CTC short BD',c,label,ref,[(q['seq'],float(q['bd_611_pct']))for q in take('bd')if q['label']==label and q['cfg']==c and q['ref']==ref])
    k={'Current':'total','567':'vs567','C8':'vsC8','A4':'vsA4'}[ref]
    add('BVI file delta',c,label,ref,[(s,-mean(float(u[k])for u in r))for s,r in by([q for q in take('bvi_bits')if q['label']==label and q['cfg']==c],lambda q:q['seq']).items()])
 export('stability',table)
if __name__=='__main__':
 queue();bvi()
 if (tb/'bd.csv').exists():stable()
