from bank import *
from zipfile import ZipFile,ZIP_DEFLATED
target=R/'training-traces.zip'
rows=csvread(R/'traces.csv')
assert len(rows)==156
paths={f"traces/{a['group']}/{a['key']}.cmt":a['hash'] for a in rows}
assert len(paths)==156 and all('..' not in p and P(p).name.endswith('.cmt')and len(P(p).parts)==3 for p in paths)
def verify():
 with ZipFile(target) as f:
    assert set(f.namelist())==set(paths)and len(f.namelist())==len(paths)
    for k,v in paths.items():
        assert hashlib.sha256(f.read(k)).hexdigest()==v,k
    print('Verified',len(paths),'files',sum(i.file_size for i in f.infolist()),target.stat().st_size,flush=True)
if __name__=='__main__':
 if not target.is_file():
    assert set(str(i.relative_to(R))for i in (R/'traces').glob('*/*.cmt'))==set(paths)
    work=R/'training-traces.zip.part'
    with ZipFile(work,'x',ZIP_DEFLATED,compresslevel=1)as f:
        for p in paths:f.write(R/p,p)
    work.rename(target)
 verify()
 if 'restore'in sys.argv:
    with ZipFile(target) as f:
        for p,h in paths.items():
            if not (R/p).exists():synced(R/p,f.read(p))
            assert sha(R/p)==h
    print('Restored',len(paths))
