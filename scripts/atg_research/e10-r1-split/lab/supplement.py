from validate import *
import numpy as np
from collections import defaultdict
V=p/'e10-n1v5';V6=p/'e10-n1v6'
W=Path.home()/'.codex/worktrees'
aux=root/'holdout';obs=root/'bin'/'Observer'
hold=idx(rows(V6/'tables/hold_catalog.csv'),'case')
ctrl=idx([r for r in rows(V6/'tables/hold_points.csv') if int(r['mode'])==0],'case')
assert len(hold)==len(ctrl)==16 and not ({x[0]for x in hold}&set(cat))
frozen=sha(tables/'routes.csv')
def paths(k):
 q=hold[k,]
 if q['cfg']=='RA':
  y=W/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
  y=y/rd(y/'ok.json')['attempt'];v=y/'stream.bin'
 else:
  y=W/('atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data' if q['seq']=='BasketballDrill' else 'atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data')/k
  v=y/'input.bin'
 lg=y/'encode.log'
 if not lg.is_file():lg=y/'encoder.log'
 assert sha(v)==q['source']and sha(lg)==q['log'],(k,lg)
 e=V/'hold'/k/'events.dat'
 if not e.exists():e=S/'traces'/k/'events.dat'
 assert sha(e)==rd(e.parent/'ok.json')['digest']
 md=re.findall(r'\[MD5:([\w,]+)\]',lg.read_text());assert len(md)==int(q['frames'])
 return v,e,md
def build():
 assets=aux/'compile';assets.mkdir(parents=True,exist_ok=True)
 src=proj/'source/Lib';O=[]
 # Observe all frozen corrections using the union of required features while reading a Current stream.
 s=(src/'CommonLib/E10Models.inl').read_text()
 s=s.replace('return project<','fd2raw=d; return project<')
 assert s.count('fd2raw=d;')>20
 put(assets/'E10Models.inl','int fd2raw=0;\n'+s)
 for lib,stem in [('CommonLib','Contexts'),('DecoderLib','BinDecoder'),('DecoderLib','VLCReader')]:
  cfg=proj/'build/vscode-r/source/Lib'/lib/'CMakeFiles'/f'{lib}.dir/flags.make'
  args=sum([shlex.split(l.split(' = ')[1])for l in cfg.read_text().splitlines()if l.startswith('CXX_')],[])
  z=(src/lib/(stem+'.cpp')).read_text()
  if stem=='BinDecoder':
   z=replace(z,'  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;', '''  const unsigned row=raw;
  extern int fd2raw;
  const unsigned saved=path.mode;
  path.mode=1;const unsigned val1=path.run(ctxId,raw,probModel);
  path.mode=17;const unsigned val3=path.run(ctxId,raw,probModel);
  path.mode=9;fd2raw=0;
  const unsigned val2=path.run(ctxId,raw,probModel);path.mode=saved;
''')
   z=replace(z,'  if (path.mode) path.advance(ctxId, raw, row, bin);','''  struct Item {uint16_t c,r,val[3];int16_t delta;int8_t slot;uint8_t tag;};
  static_assert(sizeof(Item)==14,"wire");
  static FILE *file=std::fopen("banks.dat","wb");
  auto tag=e10::fd2::partid(ctxId,unsigned(std::clamp(int(path.a.kind)-1,0,3)));
  Item q{uint16_t(ctxId+2048*bin),uint16_t(raw),{uint16_t(val1),uint16_t(val2),uint16_t(val3)},int16_t(fd2raw),path.slot,uint8_t(tag)};
  if(!file||fd2raw < -32768||fd2raw > 32767||fwrite(&q,sizeof(q),1,file)!=1)std::abort();
  path.advance(ctxId,raw,val2,bin);''')
  elif stem=='VLCReader':
   z=replace(z,'  if (pcSPS->m_e10Mode)\n  {\n    msg(INFO, "FD2 R1','  CHECK(pcSPS->m_e10Mode,"expected Current");\n  pcSPS->m_e10Mode=210;\n  if (pcSPS->m_e10Mode)\n  {\n    msg(INFO, "FD2 R1')
  f=assets/(stem+'.cpp');o=f.with_suffix('.o');put(f,z)
  subprocess.run(['g++','-I'+str(assets),'-I'+str(src/lib),*args,'-c',f,'-o',o],check=True);O.append(str(o))
 dr=proj/'build/vscode-r/source/App/DecoderApp'
 v=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 i=v.index('-o');v[i+1]=str(obs);v[i:i]=O;subprocess.run(v,cwd=dr,check=True)
def observe(k,pin,source,md):
 path=aux/k;f=path/'banks.dat'
 s=run([obs,'-b',source,'--SEIDecodedPictureHash=1'],path,'observe',pin)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(path/'observe.log').read_text())==md
 assert f.stat().st_size%14==0;return f
def check():
 k='LB_BQMall_s64_f32_q32';w=observe(k,0,ref(k),cases[k]['md5'])
 a=np.fromfile(w,dtype='<i2').reshape(-1,7);b=np.fromfile(wd(k)/'banks.dat',dtype='<i2').reshape(-1,7)
 assert a.shape==b.shape
 for t in (0,1,2,3,4,6):assert (a[:,t]==b[:,t]).all(),(t,np.where(a[:,t]!=b[:,t])[0][:12])
 use=(b[:,6]&255)!=255;assert (a[use,5]==b[use,5]).all()
 put(aux/'observer.json',dict(rows=len(a),slot=int(sum(use)),digest=sha(obs),match='all selected fields'))
 w.unlink();log('observer verified',k,len(a))
def one(k,cpu):
 path=aux/k;tag=path/'done.json';src,ev,md=paths(k);u=ctrl[k,];q=hold[k,]
 if tag.exists():
  old=rd(tag);assert old['frozen']==frozen and old['observer']==appid(obs)and old['points']==sha(path/'points.csv');return rows(path/'points.csv')
 f=observe(k,cpu,src,md);out=path/'packed.dat';arm=meta/'hold.list'
 run([root/'bin/router',ev,f,arm,out,path/'usage.csv'],path,'replay',cpu)
 orig=src.read_bytes();base=count(orig);n=int(q['frames'])
 assert int(u['bits'])==base and u['reference']==q['source']
 codes={int(x['mode']):x for x in allm};table=[];used=[]
 for code,pay in payload(orig,out,[65535]+list(codes),n):
  if code==65535:assert orig==pay;continue
  a=codes[code];v=signal(pay,int(a['sps'],16));bits=count(v);h=bits-count(pay)
  assert h in [24,48]
  m=a['name']
  if m in ('X3','X5',groupkey(3,7)):
   test=path/f'{code}.bin';test.write_bytes(v)
   run([dec,'-b',test,'--SEIDecodedPictureHash=1'],path,'dec'+str(code),cpu)
   text=(path/f'dec{code}.log').read_text();assert ('identity='+a['sps']) in text
   assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)==md
   used.append(m);test.unlink()
  table.append(dict(id=idstr(m),method=m,mode=code,case=k,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],start=q['start'],frames=n,bits=bits,ref_bits=base,header=h,fps=u['fps'],y=u['y'],u=u['u'],v=u['v'],source=q['source'],digest=hashlib.sha256(v).hexdigest()))
 assert len(table)==210 and len(used)==3
 write(path/'points.csv',table);put(tag,dict(case=k,frozen=frozen,observer=appid(obs),points=sha(path/'points.csv'),current=sha(src),decoder=appid(dec),frames=n,verified=' '.join(used),trace=sha(ev),mode=sha(arm)))
 f.unlink();out.unlink();cold(ev);log('hold',k)
 return table
def apply():
 build();check()
 put(meta/'hold.list','65535 '+'0'*21+'\n'+''.join(f"{q['mode']} {q['route']}\n"for q in allm))
 def lane(i):return sum((one(k[0],2*i)for k in list(hold)[i::4]),[])
 with cf.ThreadPoolExecutor(4)as p0:allv=sum(p0.map(lane,range(4)),[])
 write(tables/'hold_points.csv',allv)
 write(tables/'hold_check.csv',[rd(aux/k/'done.json') for k, in hold])
 os.sync()
if __name__=='__main__':
 if 'precheck'in sys.argv:
  for k, in hold:paths(k)
  print('holdout sources ok')
 else:apply()

