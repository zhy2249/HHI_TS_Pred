from four import *
def aggregate():
 sums=[];checks=[]
 for group in ('train','select','check'):
  sub=take('verify_'+group)
  for key in ('LB','RA','all'):
   rows=[s for s in sub if s['width']=='8' and (key=='all'or co[s['i']]['cfg']==key)]
   z={k:sum(int(x[k])for x in rows)for k in ('n','active','skip','sites','repeat','reads','writes','ep')}
   assert z['reads']==z['writes']
   sums.append(dict(part=group,cfg=key,points=len(rows),**z,vector_before=z['active']*16,vector_after=z['active']*16-z['repeat']*10,loadpct=z['repeat']*10/(16*z['active'])*100))
  for r in sub:checks.append(dict(part=group,**r))
 export('traffic',sums);export('verified',checks)
 a=[]
 for label,prior,nb,pers,extra in [('R38','Profile8',38,0,123040),('R10','Profile4',10,0,75008),('P128','Profile8',38,128,123360),('L128','Profile4',10,128,75328)]:
  profile=root/'path3/work'/(prior+'.param')
  a.append(dict(label=label,base=prior,params=profile.stat().st_size,profile=sha(profile),groups=nb,shared=pers,model_delta=98 if pers else 0,cal_rom=321+(38 if nb==10 else 0),history=32+28*nb+2*pers,live=extra,cache=32 if pers else 0))
 export('memory',a)
 for tag in ['Q16_select_summary']:
  export('short_'+tag,[{k:u for k,u in z.items()if not re.match('r[0-9]+$',k)}for z in take(tag)if z['label'].endswith('_6')and z['scale']=='1'])
 meta={r['label']:(r['base'],r['slots'])for r in take('arc_select_points')}
 export('comparison',[dict(part=key,base=meta[u['label']][0],slots=meta[u['label']][1],**u)for key in ['train','select','check']for u in take('arc_'+key+'_roll')])
 export('path_counts',[dict(part=key,**u)for key in ['train','select']for u in take('wave_'+key)])
 export('sign',[dict(test=tag,**u)for tag in ['loop','correlate','shape','tree']for u in take(tag+'_roll')])
if __name__=='__main__':aggregate()
