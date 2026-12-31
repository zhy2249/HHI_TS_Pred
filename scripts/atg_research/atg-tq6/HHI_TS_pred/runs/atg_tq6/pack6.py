from combined6 import *
from zipfile import ZipFile,ZIP_DEFLATED
import difflib
def package():
 parent=T5/'TQ5-solo-source.zip';host=T5/'TQ5-HHI.zip'
 assert sha(parent)=='baf69827463d3a7af1639ca95c549253a18daa3afe1318b252698bad6f384113'
 assert sha(host)=='7e9913f7e58da5f067ea564a2b1980cd4482b2f4c1006d05ae18d95229390398'
 changed=[];diff=''
 with ZipFile(host)as oldhost,ZipFile(parent)as oldsrc:
    allnames=oldhost.namelist()
    assert set(n[4:]for n in allnames if n.startswith('HHI/source/'))==set(oldsrc.namelist())
    for name in allnames:
        f=deploy/name[4:];prior=oldsrc.read(name[4:])if name.startswith('HHI/source/')else oldhost.read(name)
        now=f.read_bytes()
        if now==prior:continue
        assert name.startswith('HHI/source/')
        mod=''.join(difflib.unified_diff(prior.decode().splitlines(keepends=True),now.decode().splitlines(keepends=True),fromfile='a/'+name[4:],tofile='b/'+name[4:]))
        diff+=mod
        changed.append(dict(file=name[4:],current=sha(f),parent=hashlib.sha256(prior).hexdigest(),lines_added=sum(x.startswith('+')for x in mod.splitlines()[2:]),lines_removed=sum(x.startswith('-')for x in mod.splitlines()[2:])))
    sequence=oldsrc.namelist()
 assert len(changed)==7,len(changed)
 synced(F/'TQ6.patch',diff);write(F/'changes.csv',changed)
 meta=[]
 for fname,nameset in [('TQ6-HHI.zip',allnames),('TQ6-source.zip',sequence)]:
    target=W6.parent/fname
    def local(name):return deploy/name.removeprefix('HHI/')
    with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6)as z:
        for item in nameset:z.write(local(item),item)
    with ZipFile(target)as z:
        assert z.testzip()==None and z.namelist()==nameset
        for item in nameset:assert z.read(item)==local(item).read_bytes()
    meta.append(dict(name=fname,files=len(nameset),sha256=sha(target)));print(meta[-1])
 save(F/'version.json',dict(archives=meta,patch=sha('TQ6.patch'),parent=sha(parent),host=sha(host),goal=sha(W6/'docs/external_inputs/TQ6.md'),lock=sha('freeze.md')))
def identities():
 dirs=[('initial S1',root6(1)),('deployed S1',deploy),('S2',root6(2)),('S3',root6(3)),('J3-S1',combined),('off',root6(0))]
 rows=[]
 for label,d in dirs:
    t=d/'source/Lib/CommonLib/TypeDef.h';text=t.read_text()
    variant=int(re.search(r'^#define JVET_BJUT_TQ6 (\d+)',text,re.M)[1])
    g=int(re.search(r'^#define JVET_BJUT_ATG_E10 (\d+)',text,re.M)[1])
    profile='Current'if label=='off'else ('D713'if g==3 else f'D66{variant}')
    for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp','CabacModelTraining','CabacTraining'):
        f=d/'bin/release'/app
        if not f.exists():continue
        rows.append(dict(case=label,app=app,e10=g,tq5=0,tq6=variant,profile=profile,macros=sha(t),weights=sha(d/'source/Lib/CommonLib/E10ModelWeights.inl'),hash=sha(f),size=f.stat().st_size))
 assert len({a['weights']for a in rows})==1
 write(F/'programs.csv',rows)
if __name__=='__main__':package()
