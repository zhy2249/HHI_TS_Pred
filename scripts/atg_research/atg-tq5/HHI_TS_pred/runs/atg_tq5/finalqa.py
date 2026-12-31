from confirm import *
import confirm,arch
def final():
 confirm.release=V/'final/HHI';arch.package=confirm.release
 app=confirm.release/'bin/release'
 check=load(V/'versions.json')
 for item in check['packages']:
    p=U.parent/item['name'];assert sha(p)==item['sha256']
    with zipfile.ZipFile(p)as data:
        assert len(data.namelist())==item['files']and data.testzip()is None
        for name in data.namelist():assert (confirm.release/name.removeprefix('HHI/')).read_bytes()==data.read(name)
 for g in (2,3):
    for n in (1,2,3,4,5):
        if (g,n)not in [(2,1),(3,1),(3,2),(3,3),(3,4),(3,5)]:continue
        assert sha(root(g,n)/'source/Lib/CommonLib/E10ModelWeights.inl')==sha(confirm.release/'source/Lib/CommonLib/E10ModelWeights.inl')
        assert sha(root(g,n)/'source/Lib/CommonLib/E10Models.inl')==sha(confirm.release/'source/Lib/CommonLib/E10Models.inl')
 with cf.ThreadPoolExecutor(2)as pool:
    a=list(pool.map(compare,[(k,1)for k in keys]))
    write(V/'published.csv',a)
    list(pool.map(qa,dev+test))
 native_probe(1)
 for i,v in enumerate(['EncoderApp','DecoderApp','DecoderAnalyserApp','CabacModelTraining','CabacModelCollect','CabacTraining']):
    assert (app/v).is_file()
 arch.fingerprints()
 emit=csvread(V/'programs.csv')
 for mode,d,n in [('checked-feedback',V/'checked/HHI',3),('support-feedback',root(3,5),5),('initial-release',V/'release/HHI',1)]:
    for name in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):
        q=d/'bin/release'/name
        if not q.exists():continue
        emit.append(dict(edition=mode,group=3,rule=n,identity=f'{marker(3,n):04X}',macro=sha(d/'source/Lib/CommonLib/TypeDef.h'),program=name,sha256=sha(q),bytes=q.stat().st_size))
 write(V/'programs.csv',emit)
 print('verified final release, both packages')
if __name__=='__main__':final()
