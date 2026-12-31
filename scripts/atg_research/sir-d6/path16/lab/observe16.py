from sixteen import *
import concurrent.futures as cf,shlex
hh=p/'e10-q2/HHI';common=hh/'source/Lib/CommonLib';lib=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source';exe=work16/'Observe16'
def parts(s,a,b):
 assert s.count(a)==1,a;s=s.replace(a,b);return s
def spec():
 src=(common/'E10Models.inl').read_text()
 src=parts(src,'  unsigned v = joint[table][addr & 31];','''  if(table>=156 && table<171) extra16::set(table-156,addr);
  if(table>=193 && table<211) extra16::set(table-193,addr);
  if(table>=229 && table<292) extra16::set(table-(table<244?229:table<259?244:table<274?259:274),addr);
  unsigned v = joint[table][addr & 31];''')
 for base,n in [(10,22),(58,4)]:
  for j in range(base,base+n):
   ptr=f'fullScore[{j}]['
   start=src.index(ptr,src.index('unsigned State::additive('))+len(ptr);end=src.index('];',start)
   src=src[:start]+f'extra16::set({j-base},'+src[start:end]+')'+src[end:]
 return '''namespace extra16{
 uint8_t z[30];
 inline unsigned set(unsigned i,unsigned addr){
  if(i>=30||addr>=64||z[i]!=255)std::abort();
  z[i]=uint8_t(addr);return addr;
 }
}
'''+src
def build():
 put(work16/'E10Models.inl',spec())
 put(work16/'collector16.hpp',(lab13/'observer.hpp').read_text().replace('#include "observer13.hpp"','''namespace extra16{
 extern uint8_t z[30];
 inline void save(unsigned g){
  static constexpr int w[]={0,0,0,0,0,0,0,22,15,0,0,18,0,0,0,15,4,15,15,18};
  static FILE*out=std::fopen("missing","wb");
  if(!out||std::fwrite(z,1,w[g],out)!=size_t(w[g]))std::abort();
 }
}''').replace('#include "fields.hpp"','#include "fields.hpp"\n#include <cstdio>\n#include <cstdlib>'))
 objs=[]
 for name in ['Contexts','CABACReader','BinDecoder','VLCReader']:
  group='CommonLib'if name=='Contexts'else'DecoderLib';where=common if name=='Contexts'else lib
  s=((common if name=='Contexts'else work)/(name+'.cpp')).read_text().replace('provider.hpp','collector16.hpp')
  if name=='BinDecoder':
   s=parts(s,'const unsigned side=path.run(ctxId,raw,probModel);','std::memset(extra16::z,255,30);const unsigned side=path.run(ctxId,raw,probModel); extra16::save(e10::families[ctxId]);')
  txt=work16/(name+'O.cpp');put(txt,s);obj=txt.with_suffix('.o')
  flags=(bd/f'Lib/{group}/CMakeFiles/{group}.dir/flags.make').read_text()
  args=sum([shlex.split(v.split(' = ')[1])for v in flags.splitlines()if v.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(work16),'-I'+str(lab),'-I'+str(where),*args,'-c',txt,'-o',obj],check=True)
  objs.append(obj)
 dr=bd/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o');args[i+1]=exe;args[i:i]=objs;subprocess.run(args,cwd=dr,check=True)
 build16('verify16',['-w']);print(sha(exe))
sources={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
def process(x,file,md,path,where):
 where.mkdir(exist_ok=True,parents=True);data=where/'missing';log=where/'read.log';mark=where/'verified.json'
 extra=path.with_suffix('.extra')
 assert sha(file)==x['source']and sha(path)==x['rich'] and extra.is_file()
 if mark.exists():
  q=json.loads(mark.read_text())
  assert q['app']==sha(exe)and q['src']==x['source']and q['new']==sha(data)and q['old']==sha(extra)and q['log']==sha(log)
  return q
 with log.open('w')as out:subprocess.run([exe,'-b',file,'--SEIDecodedPictureHash=1'],stdout=out,stderr=out,check=True,cwd=where)
 check=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
 assert check==md and len(check)==int(x['frames']) and sha(file)==x['source']
 ans=subprocess.check_output([work16/'verify16',path,x['regular'],x['ep'],d5/'meta/teacher.txt'],cwd=where,text=True).split()
 assert ans[0]==x['frames']and int(ans[1])==int(x['regular'])+int(x['ep'])and ans[2]==x['regular']
 assert int(ans[3])==int(ans[4])+extra.stat().st_size and int(ans[4])==data.stat().st_size
 for f in [log,data]:
  with f.open('rb')as h:os.fsync(h.fileno())
 q=dict(i=x['i'],app=sha(exe),src=x['source'],new=sha(data),old=sha(extra),log=sha(log),**dict(zip('frames n regular columns missing'.split(),ans)))
 put(mark,json.dumps(q));(where/'exact.tmp').unlink();return q
def one(x):
 i=x['i'];z=sources[x['source']];f=Path(z['file'])
 assert f.suffix=='.bin'and 'BVI-DVC'in f.parts and 'Bitstreams'in f.parts and z['role']=='bvi'and x['cfg']==z['config']and z['seq']==x['seq']
 return process(x,f,z['md5'],d5/'bvi'/i.zfill(3)/'sample.rich',work16/'keys'/i.zfill(3))
def main(args):
 for part in args:
  if part=='build':build();continue
  if part not in ('train','select','check'):print(one(co[part]));continue
  rows=[]
  with cf.ThreadPoolExecutor(2)as pool:
   for v in pool.map(one,[x for x in co.values()if x['part']==part]):rows.append(v);print(part,len(rows),v['i'],v['missing'],flush=True)
  save16('keys_'+part,rows)
if __name__=='__main__':main(sys.argv[1:])
