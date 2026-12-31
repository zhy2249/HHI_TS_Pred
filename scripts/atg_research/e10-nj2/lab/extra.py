from native import *
import play as playlib
from rate import led
import struct
# No re-selection or new training after these windows are added.
U=Path.home()/'.codex/worktrees';folder=root/'later'
topics=['LB_PartyScene_s320_f32','LB_KristenAndSara_s448_f32','LB_RaceHorsesC_s32_f32','RA_BQSquare_s96_n33']
names1=('R','H','Pr','M30','M32','M34','M36','PrM','Hist','Private','Equal','Solo','Pooled','Mask')
methods=list(dict.fromkeys(aliases[m+'-'+scope]for m in names1 for scope in ('ALL','minus1','1','Full','Six')))
extra_cases={};rawfiles={};details={}
def inspect0():
 prevset={t['source']for t in tests.values()}|{r['source']for r in get('bvi')}
 for key,qp in itertools.product(topics,[22,27,32,37]):
  k=key+'_q'+str(qp);cfg,name,start,n=key.split('_')
  if cfg=='RA':
   dr=U/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference';h=rd(dr/'ok.json')
   dr=dr/h['attempt'];z=dr/'stream.bin';sh=h['outputs']['stream.bin']
   assert sha(dr/'encode.log')==h['outputs']['encode.log']and '--IntraPeriod=64'in h['signature']['flags']
  else:
   pre='atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data' if name=='RaceHorsesC'else'atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data'
   dr=U/pre/k;z=dr/'input.bin';h=rd(dr/'ready.json');sh=h['hash']
  assert sha(z)==sh and sh not in prevset,k
  s=dr/'encode.log';msg=s.read_text();frames=int(n[1:]);md=re.findall(r'\[MD5:([\w,]+)\]',msg)
  assert len(md)==frames and (cfg=='RA'or md==h['md5'])
  v0=next(u.split()for u in msg.splitlines()if re.match(r'^\s*'+str(frames)+r'\s+a\s+',u))
  fps={'KristenAndSara':60,'RaceHorsesC':30,'PartyScene':50,'BQSquare':60}[name]
  bits=count(z.read_bytes());rate=bits*fps/1000/frames
  assert abs(rate-float(v0[2]))<.00011,(k,rate,v0[2])
  psnr=[struct.unpack('>d',bytes.fromhex(a))[0]for a in v0[7:10]]
  assert all(abs(float(v0[j+3])-psnr[j])<.00006 for j in range(3))
  q=dict(case=k,window='later',cfg=cfg,seq=name,qp=qp,start=int(start[1:]),frames=frames,ip=64 if cfg=='RA'else -1,source=sh,log=sha(s),ref_bits=bits,ref_rate=rate,fps=fps,y=psnr[0],u=psnr[1],v=psnr[2])
  extra_cases[k]=q;rawfiles[k]=z,md,folder/k/'events.dat'
 write(tables/'later_cases.csv',list(extra_cases.values()))
def one(k,pin):
 d=folder/k;q=extra_cases[k];f,md,ev=rawfiles[k]
 mark=d/'verified.json'
 if mark.exists():
  prev0=rd(mark);assert prev0['results']==sha(d/'replay/points.csv')and prev0['app']==appid(dec)
  return rows(d/'replay/points.csv'),rows(d/'checked.csv'),prev0
 for ap,kind in ((S/'bin/TraceReader','events'),(Y/'bin/Observe','bank'),(L/'bin/Observe','address')):
  run([ap,'-b',f,'--SEIDecodedPictureHash=1'],d,kind,pin)
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(d/(kind+'.log')).read_text())==md
 data=np.memmap(d/'n1.dat',mode='r',dtype=wire)
 r=rd0=dict(**q,banks=sha(d/'banks.dat'),trace=sha(ev),events=len(data),regular=(d/'banks.dat').stat().st_size//14,data=sha(d/'n1.dat'))
 playlib.tests[k]=r;playlib.cat[k,]=r
 samples=playlib.play(k,pin);checked=[]
 for h in ('H-ALL','M30-ALL','M34-ALL','PrM-ALL'):
  code=tab[h,];bs=bit(k,h);p0=next(a for a in samples if a['name']==h)
  assert sha(bs)==p0['digest']
  u=run([dec,'-b',bs,'--SEIDecodedPictureHash=1'],d,h,pin)
  text=(d/(h+'.log')).read_text()
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)==md and 'mode='+code['id']+' identity='+code['sps']in text
  checked.append(dict(case=k,name=h,stream=sha(bs),app=appid(dec),status=u['status'],frames=len(md)))
 write(d/'checked.csv',checked)
 rec=dict(**r,results=sha(d/'replay/points.csv'),app=appid(dec))
 put(mark,rec);del data
 for file in (ev,d/'banks.dat',d/'n1.dat',d/'sf.dat'):file.unlink(missing_ok=True)
 log('verified',k);return samples,checked,rec
def execute():
 sel=[q for q in modes if q['name']in methods]
 playlib.banks=lambda k:folder/k/'banks.dat'
 playlib.zpath=lambda k:folder/k/'n1.dat'
 playlib.sourcepaths=lambda k:rawfiles[k]
 playlib.usecases=lambda k:sel
 playlib.path=lambda k:folder/k
 playlib.keep=lambda q,k:q['name'] in ('M34-ALL','M30-ALL','H-ALL','PrM-ALL')
 def lane(i0):return [one(k,2*i0) for k in list(extra_cases)[i0::3]]
 with cf.ThreadPoolExecutor(3)as th:out=sum(th.map(lane,range(3)),[])
 write(tables/'later_points.csv',sum([x[0]for x in out],[]))
 write(tables/'later_decodes.csv',sum([x[1]for x in out],[]))
 write(tables/'later_proof.csv',[x[2]for x in out])
def aggregate():
 a=get('points')+get('later_points')
 v=idx(a,'name','case')
 for r in a:v['Current',r['case']]=dict(r,bits=r['ref_bits'],rate=r['ref_rate'])
 sets0={'newLB':topics[:3],'newD':topics[-1:],
 'LB7':['LB_BQMall_s64_f32','LB_BasketballDrill_s64_f32',*topics[:3],'LB_FourPeople_s96_f32','LB_Johnny_s64_f32'],
 'RAC':['RA_BQMall_s256_n33','RA_PartyScene_s96_n33','RA_RaceHorsesC_s128_n33','RA_BasketballDrill_s192_n33']}
 out=[];curves=[]
 for label,names0 in sets0.items():
  for scope in ('ALL','minus1','1','Full','Six'):
   seen=set()
   for name0 in names1:
    u=aliases[name0+'-'+scope]
    for b in ['Current']+[aliases[k+'-'+scope]for k in ('H','R','Pr','Private','Equal','M30')]:
     if (u,b)in seen:continue
     seen.add((u,b));rr=[];wins=ties=0
     for topic in names0:
      pts=[]
      for qp in [22,27,32,37]:
       k=topic+'_q'+str(qp)
       p0=dict(qp=qp,test_record_status='pass',anchor_record_status='pass',status='measured')
       r0,r1=v[u,k],v[b,k];assert r0['source']==r1['source']
       wins+=int(r0['bits'])<int(r1['bits']);ties+=r0['bits']==r1['bits']
       for tag,y in [('test',r0),('anchor',r1)]:
        p0[tag+'_rate_kbps']=float(y['rate'])
        for key in 'yuv':
         assert y[key]==r0[key];p0[tag+'_psnr_'+key+'_db']=float(y[key])
       pts.append(p0)
      t=led.sequence_result(pts);assert t['status']=='complete'and not t['imputed_points']
      z=dict(group=label,trial=u,ref=b,segment=topic,**{k:t[k]for k in led.BD})
      curves.append(z);rr.append(z)
     out.append(dict(group=label,trial=u,ref=b,**{k:stats.mean(t[k]for t in rr)for k in led.BD},count=len(rr),wins=wins,ties=ties))
 write(tables/'later_curves.csv',curves);write(tables/'later_summary.csv',out)
 print('complete',len(curves),len(out))
if __name__=='__main__':
 inspect0()
 if 'run'in sys.argv:execute()
 if 'agg'in sys.argv:aggregate()
