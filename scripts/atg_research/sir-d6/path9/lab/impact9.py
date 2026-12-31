from nine import *
def investigate(write=True):
 recv=tab9('isolate9')
 assert len(recv)==245
 charges={(x['i'],x['label']):x for x in tab9('bvi_bits')}
 out=[]
 for i,rows in by(recv,lambda r:r['i']).items():
  cfg=co[i];assert cfg['part']=='check'and len(rows)==7
  x={int(r['mode']):r for r in rows}
  assert x[3]['digest']==charges[i,'Flow8']['rowhash']
  assert abs(float(x[3]['bits'])-float(charges[i,'Flow8']['nominal']))<1e-5
  p=lambda j,k:100*(float(x[j]['bits'])-float(x[k]['bits']))/int(cfg['bits'])
  out.append(dict(i=i,seq=cfg['seq'],cfg=cfg['cfg'],qp=cfg['qp'],read=p(0,1),write=p(0,2),both=p(0,3),joint=p(0,3)-p(0,1)-p(0,2),add_read=p(2,3),add_write=p(1,3),vs_independent=p(5,4),compressed=p(4,3),vs_ordinary=p(6,3),vs_refit_total=p(5,3),vsProj4=charges[i,'Flow8']['ideal']))
 fields=list(out[0])[4:]
 agg=report(out,fields,[])
 for item in agg:
  part=[u for u in out if item['cfg']==u['cfg']]
  for k in ['vs_independent','compressed','vs_ordinary','vs_refit_total']:
   item[k+'_wins']=sum(u[k]>0 for u in part)
  print(item['cfg'],*[round(item[k],5)for k in fields],item['vs_independent_wins'],item['vs_ordinary_wins'])
 for tag,v in [('isolated',out),('effects',agg)]:
  if write:save9(tag,v)
  else:assert tab9(tag)==[{k:str(q)for k,q in a.items()}for a in v]
if __name__=='__main__':investigate()
