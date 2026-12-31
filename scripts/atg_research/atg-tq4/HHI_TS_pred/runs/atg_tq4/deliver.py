from ref import *
from zipfile import ZipFile,ZIP_DEFLATED
def package(label):
    r=R/label/'HHI'
    f=R/('native-plan.json'if label=='P1'else'uplan.json')
    plan=jsonfile(f)
    for path,h in plan['sha'].items():assert sha(r/path)==h
    files=[p.relative_to(r) for name in ('source','cfg','thirdparty','tests','models','cmake','scripts') for p in sorted((r/name).rglob('*'))if p.is_file()]
    files+=[P(k)for k in ('Makefile','CMakeLists.txt','CMakePresets.json','README.md','COPYING')]
    assert not any(q.suffix in ('.o','.yuv','.bin','.log','.pyc')for q in files)
    ch=[dict(file=str(t),base=sha(W/t)if (W/t).exists()else'new',candidate=sha(r/t))for t in files if t.parts[0]=='source' and(not(W/t).exists()or sha(r/t)!=sha(W/t))]
    save(R/('src'+label+'.csv'),ch);print('changed',len(ch),label,flush=True)
    for sourceOnly in (True,False):
        dest=W.parent/('TQ4-'+label+('-source.zip'if sourceOnly else'-HHI.zip'))
        with ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=4)as z:
            for q in files:
                if not sourceOnly or q.parts[0]=='source':z.write(r/q,str(q)if sourceOnly else 'HHI/'+str(q))
        with ZipFile(dest)as z:
            assert z.testzip()is None
            for q in z.namelist():assert hashlib.sha256(z.read(q)).hexdigest()==sha(r/(q if sourceOnly else q[4:]))
            if not sourceOnly:
                fresh=R/('clean'+label)
                assert not fresh.exists()
                z.extractall(fresh)
            print(dest.name,len(z.namelist()),sha(dest),flush=True)
if __name__=='__main__':
 for label in sys.argv[1:]:package(label)
