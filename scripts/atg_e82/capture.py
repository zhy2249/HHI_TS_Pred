"""Optional. Recover E8 views and true bins on the supplied Current bitstreams only."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'atg_e81'))
from streams import read,sha
reader,data,out=map(Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
items=[]
for z in json.loads((data/'inputs.json').read_text()):
    p=data/z['0']['file']
    assert sha(p)==z['0']['sha256']
    n=z['frames']
    assert read(reader,p,out/'data'/z['name'],n)==z['md5']
    items.append(z['set']+' '+z['name']+' '+str(n))
    print(z['name'],flush=True)
(out/'local.txt').write_text('\n'.join(items)+'\n')
