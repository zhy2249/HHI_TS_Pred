"""Prepare a fixed, local-only set of E8.1 bitstreams. The manifest can be published without raw files."""
from pathlib import Path
from time_decode import cases,sha
import sys,shutil,json
root,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
rows=[]
for scope in ('short','long'):
    for name,n,a,b,ref in cases(root,scope):
        row={'set':scope,'name':name,'frames':n,'md5':ref}
        for m,orig in [(0,a),(3,b)]:
            if scope=='short':
                assert sha(orig)==sha(root/'native'/name/f'v{m}'/'stream.bin')
            x=dest/name/f'v{m}.bin'
            x.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(orig,x)
            row[str(m)]=dict(file=str(x.relative_to(dest)),sha256=sha(x),bytes=x.stat().st_size)
        rows.append(row)
(dest/'inputs.json').write_text(json.dumps(rows,indent=2)+'\n')
print('frozen input set',len(rows),sha(dest/'inputs.json'))
