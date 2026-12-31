from base import *
def run():
 ref=idx([v for v in loadfile(directory/'nj3/q2/points.csv') if v['id']in ('0','567')],'case','id')
 out=[]
 ref0=idx(get('panel'),'cid'); assert len(ref)==128
 for r in get('bv_primary'):
  a,b=ref[r['case'],'0'],ref[r['case'],'567'];s=ref0[r['cid'],]
  assert a['bits']==b['ref_bits']==r['bits'] and a['source']==b['source']==s['source']
  assert all(a[k]==b[k]==s[k]for k in ['y','u','v','qp','frames','cfg','seq'])
  val=100*(1-int(b['bits'])/int(a['bits']))
  out.append(dict(cid=r['cid'],case=r['case'],cfg=r['cfg'],seq=r['seq'],window=r['window'],qp=r['qp'],current_bits=a['bits'],old567_bits=b['bits'],current_hash=a['source'],old567_hash=b['digest'],old567_packet=val,old567_nominal=r['base'],diff=val-float(r['base']),new_nominal=r['total'],extra_nominal=r['inc']))
 save('bv_measure',out)
 for cfg in ['LB','RA']:
  ids={r['cid']for r in get('bv_scope')if r['scope']=='core' and r['cfg']==cfg}
  z=[v for v in out if v['cid']in ids]
  print(cfg,mean(v['old567_packet']for v in z),mean(v['diff'] for v in z),max(abs(v['diff'])for v in z))
if __name__=='__main__':run()
