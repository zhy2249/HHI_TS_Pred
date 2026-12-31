from thirtytwo import *
import compile16 as src
import numpy as np,inspect,shlex
options=[('Warm32','S22',0xD741),('Few32','SF',0xD742),('Rare32','SU',0xD743)]
def rewrite(name):
 plan=next(q for q in tab32('policy')if q['name']==name);meta=[r for r in tab16('mixed_layout')if r['key']=='Z4']
 active={};offset=0;groups=[0]*20
 for q in tab32('members'):
  if q['name']!=name:continue
  t=int(q['idx']);active[t]=(offset,int(q['shift']))
  offset+=int(q['size']);groups[int(q['family'])]+=1
 assert int(plan['state'])==2*offset and int(plan['width'])==16
 sign=np.fromfile(work21/'signs.data','i1').reshape(20,30)
 old=src.cl;src.cl=work16/'definition'
 try:
  source=inspect.getsource(src.generate)
  def core(adapt):
   u=source.replace('def generate(key):','def split_terms(key,sign):')
   u=u.replace('   seen=set()', '   seen=set();counts=[0,0]')
   u=u.replace("     l=a0[1]+' += '","""     slot=int(sign[g,h]<0);lane=2*slot+(counts[slot]&1);counts[slot]+=1
     l=a0[1][:-1]+str(lane)+' += '""")
   body='''inline unsigned finish(unsigned, int plus,int minus){
 return unsigned(32768+std::clamp(plus+minus,-192,192))+(unsigned(32768+std::clamp(plus-minus,-192,192))<<16);
}'''
   if adapt:
    u=u.replace('     calls.append(table)',"""     mask=int(layout[table]['mask'])
     compact=address(grab[2],mask)if mask else '0'
     off,gain=selection32.get(table,(-1,0))
     start=l.index(' += ')+4
     l=l[:start]+'256*('+l[start:-1]+')+online32::state.read<%d,%d,%d>(%s);'%(off,1 if coef>0 else -1,gain,compact)
     calls.append(table)""")
    body=body.replace('plus+minus','online32::Data::signRound(plus+minus,256)').replace('plus-minus','online32::Data::signRound(plus-minus,256)')
   u=u.replace('inline unsigned finish(unsigned, int s){return unsigned(32768+std::clamp(s,-192,192));}',body)
   ctx=vars(src).copy();ctx['selection32']=active;exec(u,ctx)
   t=ctx['split_terms']('Z4',sign)
   z,n=re.subn(r'finish\(raw,\s*\(([ds])0\s*\+\s*[ds]1\)\s*\+\s*\([ds]2\s*\+\s*[ds]3\)\)',r'finish(raw,(\g<1>0+\g<1>1),(\g<1>2+\g<1>3))',t)
   assert n==35;return z
  assert core(False)==(lab21/'Contributions21.inl').read_text()
  text=core(True)
 finally:src.cl=old
 assert '256*('in text and offset<=32767
 assert set(int(x)for x in re.findall(r'state.read<([0-9]+),',text))==set(a[0]for a in active.values())
 if name=='S22':assert 'read<-1,'not in text

 return text,offset,max(groups)
def prepare(host,name,scheme,code):
 h=Path(host).resolve();b=work30/'Slim30';w=work32/name;w.mkdir(exist_ok=True)
 base=h/'source/Lib/CommonLib'
 s,cells,extra=rewrite(scheme)
 put(w/'Contributions32.inl',s)
 header=f'#define CAPACITY32 {cells}\n#define PENDING32 {extra}\n#include "online32.hpp"\n'
 data=header+(base/'Contexts.cpp').read_text().replace('"E10Models.inl"','"Contributions32.inl"')
 put(w/'Ctx32.cpp',data)
 vlc=(b/'RouteVLC.cpp').read_text().replace('0xD721','0x%04X'%code).replace('D6-30','D6-32').replace('Slim30',name)
 put(w/'RouteVLC.cpp',vlc)
 r=(b/'RouteBin.cpp').read_text().replace('0xd721',hex(code)).replace('D6-30','D6-32')
 r=r.replace('  path.start();','  online32::state.reset();path.start();').replace('  const unsigned value=path.run','  online32::state.begin();\n  const unsigned value=path.run')
 r=r.replace('  stage2::state.commit(temp','  online32::state.commit(row,bin);\n  stage2::state.commit(temp')
 assert r.count('online32::state.commit')==1 and 'path30/work/Slim30.bin'in r
 put(w/'RouteBin.cpp',header+r);put(w/'Ratio28.h',(b/'Ratio28.h').read_text())
 return w,cells,extra
def build(host,name,scheme,code):
 h=Path(host).resolve();base,cells,extra=prepare(h,name,scheme,code);cfg=h/'build/vscode-r/source'
 objs=[]
 for key,lib in [('Ctx32','CommonLib'),('RouteBin','DecoderLib'),('RouteVLC','DecoderLib')]:
  args=['g++',*['-I'+str(root/f'path{i}/lab')for i in range(32,1,-1)],'-I'+str(lab),'-I'+str(d5/'meta'),'-I'+str(h/f'source/Lib/{lib}')]
  if os.getenv('D6_BUILD_PATH'):args+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
  flags=cfg/f'Lib/{lib}/CMakeFiles/{lib}.dir/flags.make'
  args+=sum([shlex.split(v.split(' = ')[1])for v in flags.read_text().splitlines()if v.startswith('CXX_')],[])
  assert '-march=native'not in args and '-msse4.1'in args
  obj=base/(key+'.o');subprocess.run(args+['-c',base/(key+'.cpp'),'-o',obj],check=True);objs.append(obj)
  with obj.open('rb')as f:os.fsync(f.fileno())
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 app=base/('Read'+name);cmd[i+1]=app;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 with app.open('rb')as f:os.fsync(f.fileno())
 print(name,cells,extra,sha(app),flush=True)
if __name__=='__main__':
 for opt in options:
  if len(sys.argv)==2 or opt[0]in sys.argv[2:]:build(sys.argv[1],*opt)
