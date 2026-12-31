from trees import *
from zipfile import ZipFile,ZIP_DEFLATED
dest=W.parent
old=B/'atg-training/CabacModelTraining-HHI.zip'
assert sha(old)=='f15d0b6ed457017079be14bbea4e90d79605e419350431fff191530924316e23'
with ZipFile(old) as src:
 names=set(src.namelist())
 current={str(f.relative_to(R)) for f in H.rglob('*') if f.is_file() and f.relative_to(H).parts[0] not in ['build','bin','lib']}
 assert names.issubset(current)
 diff=sorted(n for n in current if n not in names or (R/n).read_bytes()!=src.read(n))
 assert all(n.startswith('HHI/source/App/CabacModelTraining/')for n in diff)and len(diff)==10,diff
 print(diff)
 full=dest/'CabacModelTraining-Z1-HHI.zip'
 inc=dest/'CabacModelTraining-Z1-patch.zip'
 for file,pack,prefix in ((full,sorted(current),''),(inc,diff,'HHI/')):
    with ZipFile(file,'w',ZIP_DEFLATED,compresslevel=6)as o:
        for n in pack:o.write(R/n,n[len(prefix):])
    print(file.name,len(pack),sha(file))
 with ZipFile(full)as new,ZipFile(inc)as patch:
    assert patch.testzip()==None and new.testzip()==None
    for n in current:
        assert new.read(n)==(patch.read(n[4:])if n in diff else src.read(n))
    new.extractall(R/'clean')
 save(R/'delivery.json',dict(previous=sha(old),HHI=sha(full),patch=sha(inc),changed=diff,files=len(current)))
