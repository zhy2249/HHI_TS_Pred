from hold32 import *
def settings(save=True):
 choices=[(8,99,0,0),(0,99,0,0)]
 for strength in (0,4,6,8):choices.extend((strength,rate,0,0)for rate in (-1,1,3))
 choices+=[(8,0,0,0),(8,2,0,0),(8,4,0,0),(7,1,0,0),(9,1,0,0)]
 choices.extend((8,1,fade,0)for fade in (4,6,8,10))
 choices.extend((8,1,0,wait)for wait in (2,4,6))
 rows=[];txt=''
 for engine,token in enumerate(['Z','S']):
  for j,(strength,rate,fade,wait)in enumerate(choices):
   name=token+str(j);x=dict(name=name,full=engine,initial=strength,rate=rate,decay=fade,ramp=wait,carry=0)
   rows.append(x);txt+=' '.join(str(s)for s in x.values())+'\n'
 if save:save32('prior_plan',rows);put(work32/'prior.txt',txt)
 else:assert tab32('prior_plan')==[{k:str(v)for k,v in r.items()}for r in rows]
 return rows
if __name__=='__main__':settings()
def assess(tag='prior',part='select',save=True):
 spec={q['name']:q for q in tab32(tag+'_plan')}
 r=tab32(tag+'_'+part);base={(z['i'],z['base']):z for z in tab32('hold')if z['online']=='0'}
 assert len(r)==len({(u['i'],u['name'])for u in r})==len(spec)*len({j for j,c in co.items()if c['part']==part})
 rows=[]
 for z in r:
  i=z['i'];v=co[i];assert v['part']==part
  a=spec[z['name']];origin='Slim30'if a['full']=='1'else 'Z4'
  control=base[i,origin];cur=base[i,'Current'];k=100/int(v['bits'])
  val=lambda key:(float(control[key])-float(z[key]))*k
  inc=val('payload');f=val('first')
  if a['rate']=='99'and a['initial']=='8':assert z['digest']==control['digest']and inc==0
  if origin=='Z4'and a['rate']=='99'and a['initial']=='0':assert z['digest']==cur['digest']
  rows.append(dict(i=i,seq=v['seq'],cfg=v['cfg'],qp=v['qp'],**a,increment=inc,total=k*(int(cur['payload'])-int(z['payload'])),first=f,later=inc-f,fee=val('nominal'),steps=int(z['writes'])/int(v['regular']),hits=int(z['mature'])/max(1,int(z['writes'])),clipped=int(z['clipped'])/max(1,int(z['writes']))))
 return group32(rows,tag+'_'+part+'_points','increment total first later fee steps hits clipped'.split(),list(next(iter(spec.values()))),tag+'_'+part+'_summary',save)
if __name__=='__main__'and len(sys.argv)>1:
 v=assess(*sys.argv[1:])
 for k,t in by(v,lambda q:q['name'][1:]).items():
  print(k,t[0]['initial'],t[0]['rate'],t[0]['decay'],t[0]['ramp'],*['%+.5f'%x['increment'] for x in t])
