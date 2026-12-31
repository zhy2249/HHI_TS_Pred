from stream import *
import difflib
from zipfile import ZipFile,ZIP_DEFLATED
package=V/'release/HHI';deliver=U.parent
def zip_release():
 orig=W.parent/'CabacModelTraining-Z1-HHI.zip'
 assert sha(orig)=='b08a778587c4a71c6269c165e9a1f72fbeb96f86bf0ba0f20dcc1856abe09296'
 records=[];diff=''
 with ZipFile(orig)as parent:
    names=parent.namelist()
    for v in names:
        f=package/v[4:];t=parent.read(v);b=f.read_bytes()
        if t==b:continue
        assert v.startswith('HHI/source/')
        a=t.decode().splitlines(keepends=True);z=b.decode().splitlines(keepends=True)
        text=''.join(difflib.unified_diff(a,z,fromfile='a/'+v[4:],tofile='b/'+v[4:]))
        diff+=text
        records.append(dict(path=v[4:],old=hashlib.sha256(t).hexdigest(),new=sha(f),added=text.count('\n+')-1,deleted=sum(t.startswith('-')for t in text.splitlines()[2:])))
 assert len(records)==15
 synced(V/'TQ5.patch',diff)
 write(V/'changes.csv',records)
 meta=[]
 for fname,scope in [('TQ5-HHI.zip','HHI/'),('TQ5-source.zip','HHI/source/')]:
    seq=[x for x in names if x.startswith(scope)]
    f=deliver/fname
    with ZipFile(f,'w',ZIP_DEFLATED,compresslevel=6)as arc:
        for key in seq:arc.write(package.parent/key,key if scope=='HHI/'else key[4:])
    with ZipFile(f)as arc:
        assert arc.testzip()is None
        for key in seq:assert arc.read(key if scope=='HHI/'else key[4:])==(package.parent/key).read_bytes()
    meta.append(dict(name=f.name,files=len(seq),sha256=sha(f)))
    print(meta[-1])
 save(V/'versions.json',dict(parent=sha(orig),packages=meta,patch=sha(V/'TQ5.patch')))
def fingerprints():
 a=[]
 for g,e,top,sub in [(2,1,root(2),'W1-F1'),(3,1,root(3),'J3-F1'),(3,2,root(3,2),'support'),(3,3,root(3,3),'feedback'),(3,4,root(3,4),'I-gate'),(3,1,package,'release'),(0,0,root(0,0),'fallback')]:
    f=top/'source/Lib/CommonLib/TypeDef.h'
    assert f'#define JVET_BJUT_TQ5 {e}' in f.read_text()and f'#define JVET_BJUT_ATG_E10 {g}'in f.read_text()
    for prog in ['EncoderApp','DecoderApp','DecoderAnalyserApp','CabacModelTraining','CabacModelCollect']:
        p=top/'bin/release'/prog
        if p.exists():a.append(dict(edition=sub,group=g,rule=e,identity=f'{marker(g,e):04X}'if g else 'Current',macro=sha(f),program=prog,sha256=sha(p),bytes=p.stat().st_size))
 write(V/'programs.csv',a)
if __name__=='__main__':zip_release()
