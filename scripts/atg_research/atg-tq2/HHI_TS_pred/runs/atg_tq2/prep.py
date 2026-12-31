from common import *
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
pack=R/'H8/HHI';delivery=W.parent
manifest=[p.relative_to(pack) for z in ('source','cfg','thirdparty','cmake','tests','models','scripts') for p in sorted((pack/z).rglob('*')) if p.is_file()]
manifest+=[P(z)for z in ('CMakeLists.txt','CMakePresets.json','Makefile','COPYING','README.md')]
assert all(q.suffix not in ('.yuv','.o','.log','.csv','.bin','.pyc') for q in manifest)
def create():
    a=[]
    for q in manifest:
        b=sha(W/q) if (W/q).is_file() else 'new'
        if q.parts[0]=='source' and b!=sha(pack/q):a.append(dict(filename=str(q),sha256=sha(pack/q),base_sha=b))
    save(R/'changes.csv',a)
    for src in (True,False):
        target=delivery/('TQ2-H8-source.zip' if src else 'TQ2-H8-HHI.zip')
        with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=6)as f:
            for q in manifest:
                if not src or q.parts[0]=='source':f.write(pack/q,str(q) if src else 'HHI/'+str(q))
        with ZipFile(target)as f:
            assert f.testzip() is None
            print(target.name,len(f.namelist()),sha(target),flush=True)
if __name__=='__main__':
    create()
    restore=R/'restore'
    assert not restore.exists()
    with ZipFile(delivery/'TQ2-H8-HHI.zip')as f:f.extractall(restore)
    for q in manifest:assert sha(restore/'HHI'/q)==sha(pack/q)
    file=restore/'HHI/source/Lib/CommonLib/TypeDef.h';s=file.read_text()
    assert s.count('#define JVET_BJUT_ATG_TQ2 1')==1
    file.write_text(s.replace('#define JVET_BJUT_ATG_TQ2 1','#define JVET_BJUT_ATG_TQ2 0'))
