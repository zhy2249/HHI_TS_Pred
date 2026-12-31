from eight import *
modes=['Edge4','关闭差值状态','仅慢窗','慢窗加差值状态','仅双窗','双窗四分之一加差值状态','仅慢窗半量','快窗四分之一和慢窗','慢窗反向']
def calc(save=True):
 data=tab8('context_probes');states=tab8('context_states')
 src=tab8('context_sources');assert len(src)==8 and len(states)==72 and len(data)==8*38*9
 d0={v['i']:v for v in tab7('ptfusion')if v['model']=='one'}
 z0={v['i']:v for v in tab7('ptfusion')if v['model']=='nostate'}
 output=[];effects=[]
 for info in src:
  i=info['i'];x=co[i];den=int(x['bits']);n=int(x['regular']);ep=int(x['ep'])
  assert x['part']=='select'and x['frames']==info['frames']and info['src']==x['source']and info['reset']=='0'
  all0=by([u for u in data if u['i']==i],lambda v:int(v['lane']))
  assert {q['hash']for q in all0[0]}=={d0[i]['digest']}
  assert {q['hash']for q in all0[1]}=={z0[i]['digest']}
  s=lambda k,g:sum(float(u[g])for u in all0[k])
  delta=lambda h,k,g:(s(h,g)-s(k,g))*100/den
  label=dict(i=i,cfg=x['cfg'],qp=x['qp'],seq=x['seq'],den=den)
  for k,ls in all0.items():
   assert len(ls)==38 and s(k,'n')==n+ep
   stat,=[v for v in states if v['lane']==str(k)and v['i']==i]
   assert int(stat['seen'])==n and int(stat['gap'])==0
   output.append(dict(**label,lane=k,mode=modes[k],gain=delta(0,k,'bits'),no_offset=delta(1,k,'bits'),raw=delta(0,k,'raw'),prior=delta(0,k,'host'),initial=delta(0,k,'initial'),later=delta(0,k,'bits')-delta(0,k,'initial'),flip=100*s(k,'changed')/(n+ep),ulevel=100*s(k,'u_change')/n,mlevel=100*s(k,'m_change')/n,clips=int(stat['clipped']),steps=int(stat['adjusted'])))
  effects.append(dict(**label,offset=delta(1,0,'bits'),slow=delta(1,2,'bits'),both=delta(1,3,'bits'),interaction=delta(0,3,'bits')-delta(1,2,'bits'),extra=delta(0,3,'bits'),substitute=delta(0,2,'bits')))
 q=report(output,['gain','no_offset','raw','prior','initial','later','flip','ulevel','mlevel'],['lane','mode'])
 for v in q:
  l=[z['gain']for z in output if z['cfg']==v['cfg']and z['lane']==v['lane']]
  assert len(l)==v['clips']==4
  v.update(win=sum(z>0 for z in l),min4=min(l),max4=max(l),low_loo=min((sum(l)-z)/3 for z in l),high_loo=max((sum(l)-z)/3 for z in l))
 e=report(effects,['offset','slow','both','interaction','extra','substitute'],[])
 for tag,z in [('ctx_points',output),('ctx_roll',q),('ctx_overlap',effects),('ctx_interaction',e)]:
  if save:save8(tag,z)
  else:assert [{k:str(x)for k,x in r.items()}for r in z]==tab8(tag)
 print('regular',sum(int(t['seen'])for t in states if t['lane']=='0'))
 for v in q:print(v['cfg'],v['lane'],*[round(v[k],5)for k in ('raw','prior','gain','no_offset','flip','win')])
 print(e)
if __name__=='__main__':calc()
