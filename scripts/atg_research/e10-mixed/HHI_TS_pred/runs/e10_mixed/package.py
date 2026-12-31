from export import *
from zipfile import ZipFile,ZIP_DEFLATED
import copy
def pack():
 stage=R/'frozen'
 source_pack('full1smooth','full3smooth',stage/'source')
 dest=R/'fixed.zip'
 initial=R/'original.zip'
 assert sha(initial)==sha(B/'e10-models/source.zip')
 touched=[]
 with ZipFile(initial)as a:
    members=[i for i in a.namelist()if not i.endswith('/')]
    assert len(set(members))==len(members)and all(n.startswith('source/')for n in members)
    assert set(members)=={str(x.relative_to(stage))for x in (stage/'source').rglob('*')if x.is_file()}
    assert len([n for n in members if n.endswith('E10Models.inl')])==1
    if not dest.exists():
        with ZipFile(R/'fixed.zip.partial','x',ZIP_DEFLATED,compresslevel=7)as b:
            for i in a.infolist():
                b.writestr(copy.copy(i),b''if i.is_dir()else (stage/i.filename).read_bytes(),compresslevel=7)
        (R/'fixed.zip.partial').rename(dest)
    with ZipFile(dest)as b:
        assert a.namelist()==b.namelist()and not b.testzip()
        for n in members:
            x=b.read(n);assert x==(stage/n).read_bytes()
            if a.read(n)!=x:
                touched.append(dict(file=n,old=hashlib.sha256(a.read(n)).hexdigest(),new=hashlib.sha256(x).hexdigest()))
    assert len(touched)==8,touched
    save(R/'files.csv',touched)
    meta=dict(variant='E10-M1',parent=sha(initial),new=sha(dest),entries=len(a.namelist()),files=len(members),trained=[sha('full1smooth.fit'),sha('full3smooth.fit')],timestamp=time.time())
    assert sum('JVET_BJUT_ATG_E10 3' in l for l in (stage/'source/Lib/CommonLib/TypeDef.h').read_text().splitlines())==1
    with dest.open('rb')as f:os.fsync(f.fileno())
    if (R/'freeze.json').exists():assert load(R/'freeze.json')['new']==meta['new']
    else:put(R/'freeze.json',meta)
    print(meta,flush=True)
if __name__=='__main__':pack()
