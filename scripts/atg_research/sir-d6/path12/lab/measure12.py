from twelve import *
def run(write=True):
 def publish(k,rows):
  if write:save12(k,rows)
  else:assert tab12(k)==[{a:str(b)for a,b in v.items()}for v in rows],k
 rows=[];check=[];historic=[]
 for scope,key,field in [('bvi','i','rowhash'),('ctc','cid','order')]:
  study=tab12('ctc' if scope=='ctc'else 'bvi_bits')
  ix={(r[key],r['label']):r for r in study}
  other={(r[key],r['label']):r for r in tab11('ctc'if scope=='ctc'else'bvi_bits')}
  if scope=='ctc':d4={r['case']:r for r in read(d5/'tables/bv_points.csv')if r['model']=='D'}
  sources={r['i']:r for r in tab12('sources_ctc'if scope=='ctc'else'sources_check')}
  for v in tab12('sites_ctc'if scope=='ctc'else'sites_check'):
   i=v['i'];k=v['label'];b=k.replace('Axis','Pulse');q=ix[i,k];w=other[i,b];anchor=ix[i,'Current'];den=int(anchor['bits'])
   assert int(sources[i]['n'])==int(v['raw'])==int(v['n'])-int(v['active']) and v['n']==q['events']
   assert q[field]==v['digest']and w[field]==v['inner']
   assert abs(float(q['nominal'])-float(v['cost']))<.0001 and abs(float(w['nominal'])-float(v['base']))<.0001
   if scope=='ctc':
    old=d4[q['case']];assert int(old['bits'])==den
    a={name:100*(float(anchor['nominal'])-float(ix[i,name]['nominal']))/den for name in ('567','A4','Pulse8')}
    historic.append(dict(label=k,cfg=q['cfg'],seq=q['seq'],**a,D4=100*(float(anchor['nominal'])-float(old['cost']))/den,candidate=100*(float(anchor['nominal'])-float(q['nominal']))/den))
   else:assert 'early'not in tab12('verified_check')[0]
   def diff(a):return (int(w[a])-int(q[a]))*100/den
   raw=int(v['raw']);s=int(v['converted']);gain=100*(float(v['base'])-float(v['cost']))/den;ep=100*float(v['early'])/den
   rows.append(dict(sample=scope,label=k,ref=b,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],i=i,gain=gain,first=ep,later=gain-ep,inside=100*float(v['inside'])/den,outside=100*float(v['outside'])/den,payload=diff('payload'),file=diff('bits'),whole=100*(den-int(q['bits']))/den,delta=int(w['bits'])-int(q['bits'])))
   check.append(dict(sample=scope,label=k,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],i=i,n=int(v['n']),raw=raw,converted=s,links=int(v['links']),planes=int(v['planes']),active=100*s/max(1,raw),density=100*raw/den,neighbors=int(v['links'])/max(1,raw),load=2*int(k[-1]) if k=='Axis4'else 12))
 fields='gain first later inside outside payload file whole'.split()
 scores=report(rows,fields,['sample','label','ref'])
 for r in scores:
  a=[t for t in rows if all(r[j]==t[j]for j in ['sample','label','cfg'])]
  r.update(win=sum(x['delta']>0 for x in a),ties=sum(x['delta']==0 for x in a),worst=min(x['file']for x in a),best=max(x['file']for x in a))
  assert abs(r['gain']-r['inside']-r['outside'])<1e-6
  print(r['sample'],r['cfg'],r['label'],*[round(r[q],6)for q in ['gain','file','outside','inside','win','ties']])
 publish('fee_total',scores);publish('fee_points',rows);publish('traffic',check)
 publish('fee_clips',report(rows,fields,['sample','label','ref','seq']));publish('fee_qp',report(rows,fields,['sample','label','ref','qp']))
 publish('capacity',report(historic,['567','A4','Pulse8','D4','candidate'],['label']))
 v=[]
 for (kind,key,cfg),g in by(check,lambda z:(z['sample'],z['label'],z['cfg'])).items():
  val=lambda k:sum(x[k]for x in g)
  v.append(dict(sample=kind,label=key,cfg=cfg,n=val('n'),raw=val('raw'),links=val('links'),converted=val('converted'),planes=val('planes'),activation=100*val('converted')/val('raw'),source=100*val('raw')/val('n'),reads=g[0]['load']*val('raw')/val('n'),hits=val('links')/val('raw')))
 publish('load',v)
if __name__=='__main__':run()

