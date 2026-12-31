from create import *
from zipfile import ZipFile,ZIP_DEFLATED
def prepare(root=HH,version='DQ8-R1'):
    dest=R/'clean'/version
    files=[q.relative_to(root)for n in ['source','cfg','models','cmake','tests','thirdparty','scripts']for q in sorted((root/n).rglob('*'))if q.is_file()]
    files+=[P(n)for n in ('Makefile','CMakeLists.txt','CMakePresets.json','COPYING','README.md')]
    assert all(p.suffix not in ('.o','.pyc','.yuv','.bin','.log')for p in files)
    original=set(p.relative_to(W) for p in (W/'source').rglob('*')if p.is_file())
    assert original.issubset(set(files))
    x=[dict(file=str(p),base=sha(W/p)if (W/p).exists()else 'new',candidate=sha(root/p))for p in files if p.parts[0]=='source'and(not (W/p).exists()or sha(W/p)!=sha(root/p))]
    print([v['file']for v in x],flush=True)
    assert not any('DecoderLib' in v['file']or 'CABACWriter.cpp' in v['file']or 'VLC' in v['file'] for v in x)
    save(R/(version+'-changes.csv'),x)
    for only in [True,False]:
        zfile=W.parent/(version+('-source.zip'if only else'-HHI.zip'))
        with ZipFile(zfile,'w',ZIP_DEFLATED,compresslevel=4)as z:
            for p in files:
                if not only or p.parts[0]=='source':z.write(root/p,str(p)if only else 'HHI/'+str(p))
        with ZipFile(zfile)as z:
            assert z.testzip()==None
            for f in z.namelist():assert hashlib.sha256(z.read(f)).hexdigest()==sha(root/(f if only else f[4:]))
            if not only:
                assert not dest.exists()
                z.extractall(dest)
        print(zfile.name,sha(zfile),flush=True)
if __name__=='__main__':prepare()
