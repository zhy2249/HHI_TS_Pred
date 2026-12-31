from core import *
import subprocess
prior=root.parent/'e10-st1/ST1_release/HHI'
def release():
 return sorted([f.relative_to(prior)for f in (prior/'source').rglob('*')if f.is_file()and f.name not in ('ST1Odds.h','ST1Calibration.h','ST1Scoring.inl')]+[q.relative_to(proj)for q in (proj/'source/Lib/CommonLib').glob('ST2*')])
def main(mode):
 top=root/'builds'/mode
 top.mkdir(parents=True,exist_ok=True)
 if mode=='universal':
  end=time.time()+1000
  while not (meta/'freeze.json').is_file():
   assert time.time()<end
   time.sleep(3)
  assert sha(proj/'source/Lib/CommonLib/ST2Model.inl')==rd(meta/'freeze.json')['model']
  target=root/'source.zip'
  with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
   for a in release():
    ent=zipfile.ZipInfo(a.as_posix(),(2026,12,26,0,0,0));ent.external_attr=0o100644<<16
    z.writestr(ent,(proj/a).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
  with zipfile.ZipFile(target)as z:
   assert not z.testzip()
   z.extractall(top)
  log('release',len(release()),sha(target))
 else:
  for a in release():
   if a.name=='ST2Model.inl':continue
   (top/a).parent.mkdir(parents=True,exist_ok=True)
   shutil.copy(proj/a,top/a)
  f=top/'source/Lib/CommonLib/TypeDef.h';put(f,replace(f.read_text(),'#define JVET_BJUT_ATG_E10_ST2 15\n','#define JVET_BJUT_ATG_E10_ST2 0\n'))
 for folder in ['cfg','scripts','cmake','models','thirdparty','tests']:shutil.copytree(prior/folder,top/folder,dirs_exist_ok=True)
 for s in ['COPYING','CMakeLists.txt','Makefile','CMakePresets.json','README.md']:shutil.copy(prior/s,top/s)
 threads=2
 log('make',mode,threads)
 res=run(['make','-j'],top,'build',env={'HHI_JOBS':str(threads)})
 dest=root/'bin'/mode;dest.mkdir(exist_ok=True)
 for n in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(top/'bin/release'/n,dest/n)
 log('built',mode,res)
if __name__=='__main__':
 for mode in sys.argv[1:]:main(mode)
