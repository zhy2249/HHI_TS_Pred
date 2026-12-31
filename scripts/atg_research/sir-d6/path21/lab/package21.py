from twentyone import *
import numpy as np,inspect
import compile16 as src
from make13 import stamp
from port12 import sub
import shlex
choices=[('Sum21',0,1,0xd698),('Split21',0,9,0xd699),('Thin21',10,1,0xd69a),('Share21',10,9,0xd69b)]
def weights():
 z=np.fromfile(work20/'realloc.bin','i1').reshape(-1,354,64)[10]
 assert hashlib.sha256(z.tobytes()).hexdigest()==tab20('realloc')[10]['digest']
 return z
def headers():
 raw=weights();q=(work21/'Reduced21.data')
 if not q.exists():
  with q.open('wb')as f:f.write(raw.tobytes());f.flush();os.fsync(f.fileno())
 assert q.read_bytes()==raw.tobytes()
 layout=[u.copy()for u in tab16('mixed_layout')if u['key']=='Z4']
 from sparseprice20 import unpack
 mask=unpack(int(next(v for v in tab20('sparse')if v['label']=='whole_12')['index']))[0]
 for u,x in zip(layout,raw):
  if not(mask[int(u['g'])]>>int(u['j'])&1):u['mask']='0'
  if int(u['bits'])==4:u['zero']=str(int(x.min()))
  u['key']='Z4'
 def records(k):
  assert k=='mixed_layout';return layout
 env=vars(src).copy();env.update(tab16=records,sig=lambda k:q,cl=work16/'definition')
 # Use exactly the same expression construction with the compact coefficients, then split at generation time
 from terms21 import generate
 generate()
 exec(inspect.getsource(src.generate),env)
 short=env['generate']('Z4')
 a=inspect.getsource(generate)
 a=a.replace("ctx=vars(src).copy()","ctx=environment.copy()").replace("'Contributions21.inl'","'SmallSplit21.inl'")
 local=dict(environment=env,src=src,inspect=inspect,work16=work16,work21=work21,lab21=lab21,lab16=lab16,np=np,put=put,re=re)
 exec(a,local);local['generate']()
 put(lab21/'SmallSum21.inl',short)
def cards():
 v=[]
 for name,base,idx,code in choices:
  row=next(r for r in tab21('controls')if int(r['idx'])==idx)
  assert row['feature']=='1'
  s=next(z for z in tab20('realloc')if z['idx']==str(base))
  h=lab16/'Sum384.inl'if not base and idx==1 else lab21/('Contributions21.inl'if not base else 'SmallSum21.inl'if idx==1 else'SmallSplit21.inl')
  v.append(dict(name=name,signal=hex(code),mask=base,idx=idx,form=row['form'],base=s['fixed'],tables=s['tables'],fixed=int(row['fixed'])-14306+int(s['fixed']),mark=row['file'],control=row['sha'],header=h.name,syntax=sha(h)))
 save21('cards',v)
def decoder():
 s=(lab18/'decoder18.cpp').read_text().replace('run18.hpp','model21.hpp').replace('direct18::MODEL18','joint21::Engine<FORM21,1>').replace('D6-18','D6-21').replace('CODE18','CODE21').replace('BASE18','BASE21')
 s=sub(s,('model->prepare(".",BASE21','model->load18("path21/work/" VALUE21,".",BASE21'),(' model->amount=r>=4096?int(r)-32768:0;', ''' model->amount=r>=4096?int(r&65535u)-32768:0;
 if constexpr(FORM21!=0)model->secondary=r>=4096?int(r>>16)-32768:0;'''))
 put(lab21/'readout21.cpp',s)
def build(host,name):
 q,=[z for z in tab21('cards')if z['name']==name]
 file=work21/q['mark'];assert sha(file)==q['control']
 host=Path(host).resolve();common=host/'source/Lib/CommonLib';dec=host/'source/Lib/DecoderLib';cfg=host/'build/vscode-r/source'
 out=work21/name;out.mkdir(exist_ok=True)
 src=(work18/'Wave18/Stage18VLC.cpp').read_text().replace('D6-18','D6-21').replace('0xD694','0x%04X'%int(q['signal'],16)).replace('"Wave18"','"'+name+'"')
 put(out/'Stage21VLC.cpp',src)
 includes=['g++','-I'+str(lab21),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(20,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):includes+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 opts=['-DFORM21='+q['form'],'-DCODE21='+q['signal'],'-DBASE21='+stamp(file),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DGATE18='+stamp(work18/'Gate18.bin'),'-DVALUE21="'+q['mark']+'"']
 def cpp(q):return sum([shlex.split(v.split(' = ')[1])for v in (cfg/f'Lib/{q}/CMakeFiles/{q}.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 ctx=work16/'Sum384/Ctx.o'
 if name!='Sum21':
  put(out/'Ctx.cpp',(common/'Contexts.cpp').read_text().replace('"E10Models.inl"','"'+q['header']+'"'))
  ctx=out/'Ctx.o'
  subprocess.run(includes+['-I'+str(common),*cpp('CommonLib'),'-c',out/'Ctx.cpp','-o',ctx],check=True)
 obj=out/'compute.o';stage=out/'Stage21VLC.o'
 subprocess.run(includes+['-O3','-std=c++17','-march=native',*opts,'-c',lab21/'readout21.cpp','-o',obj],check=True)
 subprocess.run(includes+['-I'+str(dec),*cpp('DecoderLib'),'-c',out/'Stage21VLC.cpp','-o',stage],check=True)
 dr=cfg/'App/DecoderApp'
 objs=[ctx,obj,stage,work15/'obj/TagNode.o',work15/'obj/StageBin.o'];cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 exe=work21/('Read21'+name);cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for f in [exe,ctx,obj,stage]:
  with f.open('rb')as h:os.fsync(h.fileno())
 print(name,sha(exe),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='gen':headers();cards();decoder()
 else:
  for name in (sys.argv[2:]or[u[0]for u in choices]):build(sys.argv[1],name)
