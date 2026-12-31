"""Reproduce J1 or the actual E8.2/S2 executable source in a NEW directory."""
from pathlib import Path
import sys,shutil,hashlib
here=Path(__file__).resolve().parent
root=here.parents[1]
def main(dest,target):
    if target not in ('J1','E82'):raise ValueError("expected J1 or E82")
    dest.mkdir(exist_ok=False,parents=True)
    manifest=here/'frozen/E83-SHA256SUMS'
    for line in manifest.read_text().splitlines():
        expected,path=line.split('  ',1)
        p=here/'frozen'/path
        if not p.exists():p=root/path
        if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError(path)
        if target=='E82':
            old=here.parent/'atg_e83/base82'/path
            if old.is_file():p=old
            if Path(path).name.startswith('Atg83'):continue
        z=dest/path
        z.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,z)
    if target=='J1':shutil.copyfile(manifest,dest/manifest.name)
    print(target,dest)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),sys.argv[2])
