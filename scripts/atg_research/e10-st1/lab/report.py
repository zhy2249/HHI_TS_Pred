from decode import *
sys.path.insert(0,str(m/'scripts'))
import ts_results_ledger as led
from emit import variants
def frames(z):
 log=Path(z['log']).read_text(errors='replace')
 pat=r'^POC\s+(\d+)\s+LId:\s*\d+ TId:\s*(\d+)\s+\(\s*(\w+),\s*([IBP])-SLICE, QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([a-f0-9,]+)\]'
 conv=lambda s:struct.unpack('>d',bytes.fromhex(s.zfill(16)))[0]
 return [dict(poc=int(pc),tid=int(t),nal=nt,slice=ft,qp=int(q),bits=int(b),y=conv(y),u=conv(u),v=conv(v),md5=md)for pc,t,nt,ft,q,b,y,u,v,md in re.findall(pat,log,re.M)]
def make(strict=True):
 led.self_test()
 base=rows(meta/'catalog.csv');src=testrows()
 points=[];slices=[];curves=[];qpdata=[];means=[];qpmeans=[]
 for cfg in ['LB','RA']:
  keys=[z for z in base if z['config']==cfg]
  assert len(keys)==8
  entries={}
  for h in keys:
   k=h['case'];t=cases[k];n=int(h['frames'])
   assert sha(t['log'])==h['log']
   f=frames(t)
   assert len(f)==n and [v['md5']for v in f]==t['md5'] and sorted(v['poc']for v in f)==list(range(n))
   assert all(abs(stats.mean(r[x]for r in f)-float(h[x]))<1e-9 for x in 'yuv')
   basepack=Path(t['file']).read_bytes();bs=[8*(len(pre)+len(u))for pre,u in nal(basepack)if typ(u)&8]
   assert sum(z['bits']for z in f)==count(basepack)==int(src[k][0]['bits'])
   for r in src[k]:
    me=r['method'];td=root/'tests/decode'/k/me
    if not (td/'done.json').exists():
     if strict:raise ValueError((k,me))
     continue
    stamp=rd(td/'done.json')
    assert stamp['stream']==r['stream']==sha(getfile(k,me)) and stamp['md5']==n
    assert stamp['binary']==sha(root/'bin'/me/'DecoderApp') and stamp['log']==sha(td/'native.log')
    assert stamp['recon']==rd(td.parent/'Current/done.json')['recon']
    if me=='Current':continue
    b=int(r['bits']);ref=int(r['ref_bits']);factor=int(h['fps'])/float(n*1000)
    row=dict(cfg=cfg,seq=t['seq'],method=me,source=r['source'],scope=int(r['scope']),case=k,start=int(h['start']),frames=n,ip=h['ip'],qp=int(h['qp']),status='measured',anchor_record_status='pass',test_record_status='pass',anchor_rate_kbps=ref*factor,test_rate_kbps=b*factor,anchor_bits=ref,test_bits=b,delta_pct=100*(b/ref-1),vcl_save=int(r['vcl_save']),signal=int(r['signal']),file_bytes=int(r['bytes']),marker=r['sps'],md5=stamp['md5'],stream=stamp['stream'],reference=t['sha256'],recon=stamp['recon'],decoder=stamp['binary'],decode_log=stamp['log'])
    for cc in 'yuv':row['test_psnr_'+cc+'_db']=row['anchor_psnr_'+cc+'_db']=float(h[cc])
    assert row['vcl_save']-row['signal']==ref-b
    entries[me,t['seq'],int(h['qp'])]=row
    points.append(row)
    raw=getfile(k,me).read_bytes()
    bb=[8*(len(pre)+len(u))for pre,u in nal(raw)if typ(u)&8]
    assert len(bb)==len(bs)==n and sum(bs)-sum(bb)==row['vcl_save']
    for j,z in enumerate(f):
     slices.append(dict(cfg=cfg,seq=t['seq'],case=k,method=me,qp0=row['qp'],order=j,**z,ref_vcl=bs[j],test_vcl=bb[j],saving_vcl=bs[j]-bb[j]))
  for h,g in combos(cfg)[1:]:
   me=identity(h,g);by=[]
   for title in ['BQMall','Johnny']:
    z=[entries.get((me,title,q))for q in (22,27,32,37)]
    if not all(z):continue
    r=led.sequence_result(z);assert r['status']=='complete',r
    b=dict(cfg=cfg,method=me,source=codes[h],scope=g,seq=title,**r,won_pts=sum(a['test_bits']<a['anchor_bits']for a in z))
    by.append(b);curves.append(b)
    for q in (22,27,32,37):
     qpdata.append(dict(cfg=cfg,method=me,seq=title,**led.qp_result(z,q)))
   if len(by)==2:
    values={b:stats.mean(x[b]for x in by)for b in led.BD}
    means.append(dict(cfg=cfg,method=me,source=codes[h],scope=g,**values,C_BQMall=by[0]['bd_611_pct'],E_Johnny=by[1]['bd_611_pct'],won_points=sum(b['won_pts']for b in by)))
    for q in (22,27,32,37):
     u=[x for x in qpdata if x['method']==me and x['cfg']==cfg and x['qp']==q]
     assert len(u)==2
     qpmeans.append(dict(cfg=cfg,method=me,qp=q,**{k:stats.mean(t[k]for t in u)for k in led.BD}))
 if strict:assert (len(points),len(curves),len(means),len(qpdata),len(slices))==(288,72,36,288,9360)
 for name,a in [('points',points),('frames',slices),('curves',curves),('mean',means),('qp',qpdata),('qp_mean',qpmeans)]:
  write(tables/(name+('.csv'if strict else'.partial.csv')),a)
 log('checked',len(points),len(curves),len(means),len(slices))
 for b in means:print(b['cfg'],b['method'],*[round(b[k],4)for k in ['bd_611_pct','C_BQMall','E_Johnny']],b['won_points'])
if __name__=='__main__':make('partial'not in sys.argv)
