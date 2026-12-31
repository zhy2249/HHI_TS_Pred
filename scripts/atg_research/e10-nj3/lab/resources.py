from native import *
def go():
 dr=root/'work/sizes';dr.mkdir(parents=True,exist_ok=True)
 vals=[]
 for name,b in [('FD2',origin),('NJ3',proj)]:
  flags=b/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
  args=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
  f=dr/(name+'.cpp')
  out='#include "Contexts.h"\nusing namespace e10;\nextern "C" {\n'
  for obj in ['State','Memory','View','TemporalPair','Evidence']:
   out+=f'char sz_{obj}[sizeof(e10::{obj})];\n'
  put(f,out+'}\n')
  obj=dr/(name+'.o')
  run(['g++','-I'+str(b/'source/Lib/CommonLib'),*args,'-c',f,'-o',obj],dr,name)
  sizes={k:int(n)for n,k in re.findall(r'(\d+) B sz_(\w+)',subprocess.check_output(['nm','-S','-t','d',obj],text=True))}
  assert 'State'in sizes
  app=b/'bin/release/DecoderApp'
  read=subprocess.check_output(['size','-A',app],text=True)
  parts={a:int(q) for a,q in re.findall(r'^(\.[A-Za-z0-9_]+)\s+([0-9]+)\s+\d+',read,re.M)}
  vals.append(dict(version=name,decoder_B=app.stat().st_size,text_B=parts['.text'],rodata_B=parts['.rodata'],**dict(sorted(sizes.items())),sha=sha(app)))
 write(tables/'binary.csv',vals)
if __name__=='__main__':go()
