from config import *
release=root/'source.zip'
def prepare(g):
 p=root/'builds'/str(g)
 p.mkdir(parents=True,exist_ok=True)
 if(p/'setup').is_file():
  assert (p/'setup').read_text()==sha(release);return p
 base=s1/'ST1_release/HHI'
 for key in ['scripts','tests','cmake','cfg','models','thirdparty']:shutil.copytree(base/key,p/key,dirs_exist_ok=True)
 for key in ['CMakeLists.txt','CMakePresets.json','Makefile','COPYING','README.md']:shutil.copy2(base/key,p/key)
 with zipfile.ZipFile(release)as z:z.extractall(p)
 f=p/'source/Lib/CommonLib/TypeDef.h'
 put(f,replace(f.read_text(),'#define JVET_BJUT_ATG_E10 3\n',f'#define JVET_BJUT_ATG_E10 {g}\n'))
 put(p/'setup',sha(release));return p
def compile(g):
 p=prepare(g);dst=root/'bin'/str(g);dst.mkdir(exist_ok=True)
 log('start',g)
 if g==3:
  c=run(['make','-j'],p,'compile',env={'HHI_JOBS':'2'})
 else:
  run(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],p,'configure')
  c=run(['cmake','--build','build/vscode-r','--target','DecoderApp','EncoderApp','-j3'],p,'compile')
 for n in ['DecoderApp','EncoderApp']+(['DecoderAnalyserApp']if g==3 else[]):shutil.copy2(p/'bin/release'/n,dst/n)
 put(dst/'built.json',dict(source=sha(release),usage=c))
 log('ready',g,c)
if __name__=='__main__':
 for g in map(int,sys.argv[1:]):compile(g)
