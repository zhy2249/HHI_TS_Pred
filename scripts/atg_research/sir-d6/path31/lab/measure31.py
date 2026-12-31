from thirtyone import *
from codec31 import cards
def inspection():
 from check31 import exe
 out=[]
 for n,count,token,src,which in cards:
  home=work31/n;obj=home/'Bin31.o';ident=(home/'Ident31.cpp').read_text();body=(home/'Bin31.cpp').read_text()
  assert 'path.run('not in body and 'path.advance('not in body and 'live31.reset()'in body and 'pcSPS->m_e10Mode = 0;'in ident
  assert 'pcSPS->m_e10Mode = e10::fromCode(uiCode)'not in ident and 'explicit31'in ident
  q=subprocess.check_output(['nm','-CS',obj],text=True)
  assert not re.search('State::(run|advance|additive|temporal|nj3|njThirty)|s16row',q)
  size,=[int(s.split()[1],16)for s in q.splitlines()if s.endswith(' live31')]
  v=subprocess.check_output(['size','-A',exe(n)],text=True)
  s={l.split()[0]:int(l.split()[1])for l in v.splitlines()if l.startswith('.')}
  weights=(8 if count==1 else 16*count)*9
  assert size==2*weights+4
  out.append(dict(label=n,code=hex(token),registers=weights,bytes=2*weights,object=size,params=0,step=count,geometry=int(count>1),spatial=int(count==4),program=sha(exe(n)),length=exe(n).stat().st_size,text=s['.text'],rodata=s['.rodata']))
 save31('resources',out)
def evaluate(part,save=True):
 z=tab31(part+'_actual');raw={(u['i'],u['label']):u for u in z}
 subset=[i for i in co if co[i]['part']==part]
 assert len(z)==len(raw)==4*len(subset)
 compact={u['label']:u for u in tab31('resources')}
 items=[]
 for i in subset:
  v=co[i];base=raw[i,'Current'];den=int(v['bits']);assert den==int(base['bits'])and v['source']==base['stream']
  for name,_,code,which,key in cards:
   origin=raw[i,name];assert int(origin['identity'],16)==code and origin['frames']==origin['checked']==base['frames']==v['frames']
   assert compact[name]['program']==origin['reader']
   assert origin['events']==base['events']and origin['signal'] in ('24','48')
   ref=lambda k:(int(base[k])-int(origin[k]))*100/den
   assert int(base['bits'])-int(origin['bits'])==int(base['charge'])-int(origin['charge'])
   if part=='select':
    grid='plan'if name=='Tiny31'else 'few';r={'Tiny31':'22','Pair31':'2','Quad31':'29'}[name]
   else:grid=which;r=key
   b,=[x for x in tab31(grid+'_'+part)if x['id']==r and x['i']==i]
   assert b['total']==origin['payload']and b['digest']==origin['digest']
   first=100*(int(b['first_ref'])-int(b['first']))/den
   codeBits=100*int(origin['signal'])/den
   paid=ref('charge');pure=ref('payload')
   items.append(dict(part=part,i=i,seq=v['seq'],cfg=v['cfg'],qp=v['qp'],label=name,ref=den,actual=int(origin['bits']),paid=paid,payload=pure,first=first,other=pure-first,signal=codeBits,wrap=pure-codeBits-paid,nominal=100*(float(b['nominal_ref'])-float(b['nominal']))/den))
 roll=report(items,'paid payload first other signal wrap nominal'.split(),['label','part'])
 for u in roll:
  v=[x['paid']for x in items if x['cfg']==u['cfg'] and x['label']==u['label']]
  u.update(win=sum(a>0 for a in v),equal=sum(a==0 for a in v),worst=min(v),best=max(v))
 for s,r in [('points',items),('roll',roll)]:
  k=part+'_fee_'+s
  if save:save31(k,r)
  else:assert tab31(k)==[{a:str(b)for a,b in w.items()}for w in r]
 return roll
if __name__=='__main__':
 inspection()
 for name in sys.argv[1:]:
  for u in evaluate(name):print(name,u['cfg'],u['label'],*[round(u[k],5)for k in ['payload','signal','wrap','paid','win','equal','n']])
