from design import *
pub=root/'release';pub.mkdir(exist_ok=True)
compact=root/'light'
def sourcezip(job,base,additional=False):
 final=pub/('ER1-'+job+'-source.zip')
 allfiles=[f.relative_to(base)for f in sorted((root/'m1/source').rglob('*'))if f.is_file()]if False else [f.relative_to(root/'m1')for f in sorted((root/'m1/source').rglob('*'))if f.is_file()]
 if additional:allfiles+=sorted(f.relative_to(proj)for f in (proj/'source/Lib/CommonLib').glob('ER*')if f.is_file())
 assert len(set(allfiles))==len(allfiles)
 with zipfile.ZipFile(final,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for n in allfiles:z.write(base/n,n.as_posix())
 with zipfile.ZipFile(final)as z:
  assert not z.testzip() and all(n.startswith('source/')for n in z.namelist())
  for n in allfiles:assert sha(base/n)==hashlib.sha256(z.read(n.as_posix())).hexdigest()
 log(job,len(allfiles),sha(final));return final
def pack():
 sourcezip('R1',root/'anchor')
 combo=sourcezip('R2-R3',proj,True)
 compact.mkdir(exist_ok=True)
 with zipfile.ZipFile(combo)as z:z.extractall(compact)
 for folder in ['scripts','cfg','cmake','models','thirdparty','tests']:shutil.copytree(proj/folder,compact/folder,dirs_exist_ok=True)
 for f in ('Makefile','CMakeLists.txt','CMakePresets.json','COPYING','README.md'):shutil.copy(proj/f,compact/f)
 cm=compact/'source/Lib/CommonLib'
 f=cm/'ERForest.inl';s=f.read_text()
 put(f,s.split('namespace {')[0]+'}\n')
 f=cm/'TypeDef.h';s=f.read_text()
 put(f,replace(s,'// ER1. 0 retrained Current, 2x R2, 3x R3, 4x R2 without new temporal data.', '''// ER1 R3 compact deployment. 0 retrained Current, 3x R3 only.
#define ER_SMALL_IMAGE 1''').replace('JVET_BJUT_ATG_ER/10 < 2 || JVET_BJUT_ATG_ER/10 > 4','JVET_BJUT_ATG_ER/10 != 3'))
 f=cm/'CommonDef.h';put(f,replace(f.read_text(),'return v>=21&&v<=47','return v>=31&&v<=37'))
 sourcezip('R3-only',compact,True)
if __name__=='__main__':
 pack()
 t=run(['make','-j'],compact,'build',env={'HHI_JOBS':'2'})
 log('lite build',t)
 for n in ('DecoderApp','EncoderApp','DecoderAnalyserApp'):shutil.copy2(compact/'bin/release'/n,compact/n)
 put(compact/'pass.json',t)
