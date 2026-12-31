from pack23 import *
from make13 import stamp
import shlex,inspect
from sparseprice20 import unpack
import compile16 as orig
import terms21
options=[('Pulse23',0,42,16,1,1,0xd6a1),('Trim23',10,42,16,1,1,0xd6a2),('Small23',18,42,16,1,1,0xd6a3),('Mini23',0,30,8,1,0,0xd6a4)]
def generate168():
 z=np.fromfile(work20/'realloc.bin','i1').reshape(-1,354,64)[18]
 q=work23/'Prior168.data';write23(q,z.tobytes());assert sha(q)==tab20('realloc')[18]['digest']
 layout=[u.copy()for u in tab16('mixed_layout')if u['key']=='Z4']
 mask=unpack(int(next(v for v in tab20('sparse')if v['label']=='bias_40')['index']))[0]
 for u,x in zip(layout,z):
  if not(mask[int(u['g'])]>>int(u['j'])&1):u['mask']='0'
  if int(u['bits'])==4:u['zero']=str(int(x.min()))
 def table(key):assert key=='mixed_layout';return layout
 env=vars(orig).copy();env.update(tab16=table,sig=lambda k:q,cl=work16/'definition')
 text=inspect.getsource(terms21.generate)
 text=text.replace('ctx=vars(src).copy()','ctx=environment.copy()').replace("'Contributions21.inl'","'Prior168.inl'")
 local=dict(environment=env,src=orig,inspect=inspect,work16=work16,work21=work21,lab21=lab23,lab16=lab16,np=np,put=put,re=re)
 exec(text,local);local['generate']()
 assert len(re.findall('static constexpr (?:u?int8_t) s16row',(lab23/'Prior168.inl').read_text()))==168
def cards():
 generate168();cards0=[]
 for n,k,v,w,r,var,code in options:
  s=tab20('realloc')[k];bankname=bank(v,True);file=work23/bankname
  hdr={0:lab21/'Contributions21.inl',10:lab21/'SmallSplit21.inl',18:lab23/'Prior168.inl'}[k]
  terms=int(s['fixed'])+file.stat().st_size+47*3*w+272+637+796+45+108
  cards0.append(dict(name=n,code=hex(code),base=k,entry=v,carrier=s['fixed'],tables=s['tables'],width=w,period=r,variable=var,pack=1,params=bankname,sha=sha(file),feedback=sha(work23/(bankname+'.pulse')),header=hdr.name,syntax=sha(hdr),prior=s['digest'],fixed=terms))
 save23('cards',cards0)
def build(host,name):
 q,=[a for a in tab23('cards')if a['name']==name]
 host=Path(host).resolve();common=host/'source/Lib/CommonLib';dec=host/'source/Lib/DecoderLib';cfg=host/'build/vscode-r/source'
 out=work23/name;out.mkdir(exist_ok=True)
 src=(work18/'Wave18/Stage18VLC.cpp').read_text().replace('D6-18','D6-23').replace('0xD694','0x%04X'%int(q['code'],16)).replace('"Wave18"','"'+name+'"')
 put(out/'Stage23VLC.cpp',src)
 includes=['g++','-I'+str(lab23),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(22,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):includes+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 f=work23/q['params'];pulse=f.with_suffix('.bin.pulse');assert sha(f)==q['sha']and sha(pulse)==q['feedback']
 opts=['-DCODE23='+q['code'],'-DBASE23='+stamp(f),'-DVALUE23="'+f.name+'"','-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DPULSE23='+stamp(pulse),'-DWIDTH23='+q['width'],'-DREPS23='+q['period'],'-DVAR23='+q['variable'],'-DPACK23='+q['pack']]
 def cpp(q):return sum([shlex.split(v.split(' = ')[1])for v in (cfg/f'Lib/{q}/CMakeFiles/{q}.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 ctx=work21/'Split21/Ctx.o' if q['base']=='0'else work21/'Share21/Ctx.o'
 if q['base']=='18':
  put(out/'Ctx.cpp',(common/'Contexts.cpp').read_text().replace('"E10Models.inl"','"'+q['header']+'"'))
  ctx=out/'Ctx.o';subprocess.run(includes+['-I'+str(common),*cpp('CommonLib'),'-c',out/'Ctx.cpp','-o',ctx],check=True)
 obj=out/'compute.o';stage=out/'Stage23VLC.o'
 subprocess.run(includes+['-O3','-std=c++17','-march=native',*opts,'-c',lab23/'readout23.cpp','-o',obj],check=True)
 subprocess.run(includes+['-I'+str(dec),*cpp('DecoderLib'),'-c',out/'Stage23VLC.cpp','-o',stage],check=True)
 dr=cfg/'App/DecoderApp';objs=[ctx,obj,stage,work15/'obj/TagNode.o',work15/'obj/StageBin.o']
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 exe=work23/name/('Read'+name);cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for a in [exe,obj,stage]:
  with a.open('rb')as h:os.fsync(h.fileno())
 print(name,sha(exe),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='gen':cards()
 else:
  for method in (sys.argv[2:]or [u[0]for u in options]):build(sys.argv[1],method)
