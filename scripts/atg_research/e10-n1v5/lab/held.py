from registry import *
from price5 import dump
from pack import signal,count,payload
import bdv5
presets=[1,3,21,38,45]
sel=[k for k in cases if k.startswith(('LB_BasketballDrill_s384_','LB_Johnny_s352_','RA_BasketballDrill_s192_','RA_PartyScene_s96_'))]
assert len(sel)==16 and not set(sel)&set(cat) and not set(sel)&set(ids)
path=root/'supplement';bank=meta/'supplement.weights'
def check(k,pin):
 d=cases[k];a=path/k;done=a/'verified.json'
 raw=Path(d['file']);ev=Path(d['events'])if 'events'in d else s2/'traces'/k/'events.dat';obs=a/'n1v5.dat';frames=int(d['frames'])
 src0=raw.read_bytes();ref=count(src0)
 used=rd(ev.parent/'ok.json');assert used['trial']['src']==sha(raw)==d['sha256'] and used['digest']==sha(ev)
 text=Path(d['log']).read_text()
 assert re.findall(r'\[MD5:([\w,]+)\]',text)==d['md5']
 m=[v.split()for v in text.splitlines()if re.search(r'^\s*\d+\s+a\s+\d',v)];assert len(m)==1
 m=m[0];y,u,v=[struct.unpack('>d',bytes.fromhex(x))[0]for x in m[7:10]]
 assert all(abs(j-float(s))<.000052 for j,s in zip([y,u,v],m[3:6]))
 cfg=(proj/'cfg/per-sequence'/(d['seq']+'.cfg')).read_text();fps=int(re.search(r'FrameRate\s*:\s*(\d+)',cfg)[1])
 assert abs(ref*fps/frames/1000-float(m[2]))<.001
 ident=dict(input=d['sha256'],events=sha(ev),bank=sha(bank),log=sha(d['log']),raw=ref,fps=fps,observer=sha(bin0/'Observer'))
 if done.exists():
  rec=rd(done);assert rec['id']==ident;return rec['rows']
 run([bin0/'Observer','-b',raw,'--SEIDecodedPictureHash=1'],a,'capture',pin)
 def verify(f):
  s=(a/f).read_text();assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)==d['md5'];return s
 verify('capture.log');out=a/'pack'
 run([bin0/'replay',ev,obs,out,a/'cost.csv',bank],a,'price',pin)
 result=[]
 for mode,b in payload(src0,out,[255]+presets,frames):
  i=mode if mode!=255 else 0;src1=signal(b,code(i))if i else b;tot=count(src1)
  assert tot==ref+8*(len(src1)-len(src0)) and tot-count(b)==(24*(1+(int(d['ip'])==32 and frames==33)) if i else 0)
  f=a/(name(i)+'.bin')
  if i:
   f.write_bytes(src1)
   run([app(i),'-b',f,'--SEIDecodedPictureHash=1'],a,name(i),pin)
   assert f'V5-{i:02}-{name(i)}'in verify(name(i)+'.log')
   if i==1:
    z=a/'old.bin';z.write_bytes(signal(b,tags[1]))
    run([app(-2),'-b',z,'--SEIDecodedPictureHash=1'],a,'original',pin)
    assert count(z.read_bytes())==tot and '0xDC01'in verify('original.log')
  result.append(dict(case=k,mode=i,method=name(i),cfg=d['config'],seq=d['seq'],qp=d['qp'],start=d['start'],frames=frames,fps=fps,ip=d['ip'],bits=tot,ref_bits=ref,signal_bits=tot-count(b),delta_pct=100*(tot/ref-1),rate_kbps=tot*fps/1000/frames,anchor_kbps=ref*fps/1000/frames,y=y,u=u,v=v,reference=d['sha256'],stream=hashlib.sha256(src1).hexdigest(),log=sha(d['log']),trace=sha(obs),events=sha(ev),status='hash_ok',verified=frames))
 put(done,dict(id=ident,rows=result));out.unlink();log(k,'ok')
 return result
def calc(data):
 led=bdv5.led;led.self_test();group=ix(data,'case','mode');curves=[];totals=[];qpdata=[]
 for c in cfgs:
  titles=list(dict.fromkeys(q['seq'] for q in data if q['cfg']==c))
  assert len(titles)==2
  for i in presets:
   for j in [0,1,3,21,38]:
    if i==j:continue
    zz=[];z=dict(cfg=c,candidate=name(i),reference=name(j),mode=i,ref=j)
    for title in titles:
     keys=sorted(k for k in sel if cases[k]['config']==c and cases[k]['seq']==title)
     assert len(keys)==4
     rows0=[];diff=[]
     for k in keys:
      q=dict(qp=int(cases[k]['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
      for field,id0 in [('test',i),('anchor',j)]:
       r=group[k,str(id0)]
       q[field+'_rate_kbps']=float(r['rate_kbps'])
       for ch in 'yuv':q[field+'_psnr_'+ch+'_db']=float(r[ch])
      rows0.append(q);diff.append(100*(int(group[k,str(i)]['bits'])/int(group[k,str(j)]['bits'])-1))
     p0=led.sequence_result(rows0);assert p0['status']=='complete'
     curves.append(dict(**z,title=title,**p0,wins=sum(t<0 for t in diff)));zz.append(curves[-1])
     for v0,diff0 in zip(rows0,diff):qpdata.append(dict(**z,title=title,delta_pct=diff0,**led.qp_result(rows0,v0['qp'])))
    totals.append(dict(**z,**{k:stats.mean(q[k]for q in zz) for k in led.BD},wins=sum(q['wins']for q in zz)))
 return {'extra_summary':totals,'extra_curves':curves,'extra_qp':qpdata}
if __name__=='__main__':
 dump(presets,bank)
 put(meta/'supplement.json',dict(cases=sel,modes=presets,bank=sha(bank)))
 def lane(i):return sum([check(k,2*i+1)for k in sel[i::4]],[])
 with cf.ThreadPoolExecutor(4)as pool:ar=sum(pool.map(lane,range(4)),[])
 write(tables/'extra_points.csv',ar)
 for fn,r in calc(read('extra_points')).items():write(tables/(fn+'.csv'),r)
 log('done',len(ar))
