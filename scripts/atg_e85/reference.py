"""Materialize exactly the predecessor source and the prior J1 / E82 baselines."""
import sys,hashlib,shutil
from pathlib import Path
t=Path(__file__).resolve().parent
root=t.parents[1]
def restore(dest,method):
    if method not in ('E82','J1','F2'):raise ValueError(method)
    dest.mkdir(exist_ok=False,parents=True)
    manifest=t/'frozen84/E84-F2-SHA256SUMS'
    paths={}
    for row in manifest.read_text().splitlines():
        expected,f=row.split('  ',1)
        p=t/'frozen84'/f
        if not p.is_file():p=root/f
        assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,f
        paths[f]=p
    if method!='F2':
        manifest=t.parent/'atg_e84/frozen/E83-SHA256SUMS'
        original={}
        for row in manifest.read_text().splitlines():
            expected,f=row.split('  ',1)
            p=t.parent/'atg_e84/frozen'/f
            if not p.exists():p=paths[f]
            assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,f
            if method=='E82':
                if Path(f).name.startswith('Atg83'):continue
                q=t.parent/'atg_e83/base82'/f
                if q.is_file():p=q
            original[f]=p
        paths=original
    for f,p in paths.items():
        target=dest/f;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,target)
    if method!='E82':shutil.copy2(manifest,dest/manifest.name)
    print(method,len(paths),'files',dest)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('checks required')
    restore(Path(sys.argv[1]),sys.argv[2])
