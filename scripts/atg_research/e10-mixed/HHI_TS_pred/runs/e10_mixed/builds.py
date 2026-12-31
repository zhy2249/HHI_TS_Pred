from shared import *
from zipfile import ZipFile
host=B/'e10-models/HHI_TS_pred/runs/e10_models/HHI'
assert sha(R/'original.zip')=='fe7004fc790b7fa89311ec6318c07d24103701cff2409583bea3b6dfe620cbd9'
def make_folder(name,source,mode):
 d=R/name;d.mkdir(exist_ok=True)
 for item in ['cfg','models','cmake','thirdparty','scripts','tests','Makefile','CMakeLists.txt','CMakePresets.json','COPYING']:
    if not (d/item).exists():
        if (host/item).is_dir():shutil.copytree(host/item,d/item)
        else:shutil.copyfile(host/item,d/item)
 for f in source.rglob('*'):
    if not f.is_file():continue
    end=d/'source'/f.relative_to(source);end.parent.mkdir(parents=True,exist_ok=True)
    x=f.read_bytes()
    if end.name=='TypeDef.h':
        x,n=re.subn(rb'^#define JVET_BJUT_ATG_E10 3$',b'#define JVET_BJUT_ATG_E10 %d'%mode,x,flags=re.M);assert n==1
    if not end.exists() or end.read_bytes()!=x:end.write_bytes(x)
 return d
def build(d,targets=('DecoderApp','EncoderApp'),threads=4):
 def run(args,log):
    with open(d/log,'ab')as f:
        subprocess.run(args,cwd=d,check=True,stdout=f,stderr=subprocess.STDOUT)
 print(time.ctime(),'build',d.name,*targets,flush=True)
 run(['cmake','-S','.','-B','build','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],'setup.log')
 run(['cmake','--build','build','--target',*targets,'-j',str(threads)],'build.log')
 print(time.ctime(),'ready',d.name,flush=True)
if __name__=='__main__':
 for v in sys.argv[1:]:
    if v.startswith('old'):
        d=make_folder(v,R/'orig/source',int(v[-1]))
        build(d,threads=4)
