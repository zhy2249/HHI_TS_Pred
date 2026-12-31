from nx import *
import observer
def variant(g):
 q=root/'bin'/('g'+str(g));q.mkdir(exist_ok=True);cp=tag(g,mx(g))
 orig=proj/'source/Lib/EncoderLib/EncLib.cpp'
 stage=q/'EncLib.cpp'
 txt=orig.read_text()
 if 'sps.nxMode=JVET_BJUT_ATG_NX;'not in txt:raise ValueError('no mode')
 put(stage,txt.replace('sps.nxMode=JVET_BJUT_ATG_NX;',f'sps.nxMode={cp};'))
 conf=observer.build/'Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make'
 opts=sum([shlex.split(l.split(' = ')[1])for l in conf.read_text().splitlines()if l.startswith('CXX_')],[])
 o=q/'EncLib.o'
 run(['g++',*opts,'-c',stage,'-o',o],q,'override')
 log('enc object',cp,sha(o))
def link():
 for g in order:
  q=root/'bin'/('g'+str(g))
  if g==6:
   q.mkdir(exist_ok=True);shutil.copyfile(proj/'bin/release/EncoderApp',q/'EncoderApp');(q/'EncoderApp').chmod(0o755)
  else:observer.link('EncoderApp',[q/'EncLib.o'],q/'EncoderApp')
  log('encoder',g,sha(q/'EncoderApp'))
if __name__=='__main__':
 if 'link'in sys.argv:link()
 else:
  for g in order[1:]:variant(g)

