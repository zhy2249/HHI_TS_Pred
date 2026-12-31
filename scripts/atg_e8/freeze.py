"""Lock the rule files and input-role plan before exposing the A windows."""
from pathlib import Path
import json,hashlib,sys
t=Path(__file__).resolve().parent
d=t.parents[1]/'docs/experiments/atg_e8'
names="current e41 e8 cal ids semantic recal sequence branch joined pooled lateral noNear past4 emerged emptyC emptyE".split()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lock(r):
    ans=dict(primary="e8",models={x:digest(r/(x+".tbl")) for x in names},
           scripts={x:digest(t/x) for x in ["model.hpp","probe.hpp","build_probe.py","learn.cpp","score.cpp","streams.py","native.py","specs.txt","controls.txt"]},
           base=digest(r/'base.tbl'),scope={x:digest(d/x) for x in ['plan.md','lock.md']})
    assert ans['models']['e8']=='0aefa3d73722dcebdbd0badec778804e2fc898ef899eed64087aa2f9cb2e9d6a'
    assert ans['scripts']['model.hpp']=='a3514253b83ef988335fd7c5fbf4b41d7d4272182fde5dc9a1176737d503fb50'
    dst=r/'lock.json'
    if dst.is_file():assert json.loads(dst.read_text())==ans
    else:dst.write_text(json.dumps(ans,indent=2)+'\n')
    print('lock',digest(dst))
if __name__=="__main__":
    if not __debug__:raise ValueError('assertions required')
    lock(Path(sys.argv[1]))
