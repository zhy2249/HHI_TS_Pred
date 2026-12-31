#!/usr/bin/env python3
"""Verify an E6-A1 release. Only user-supplied existing archives are replayed."""
from pathlib import Path
import sys,math,json,re,hashlib,subprocess,argparse

here=Path(__file__).resolve().parent
root=here.parents[1]
lean=root/'lean/ATG6A1'
doc=root/'docs/experiments/atg_e6_a1'
out=root/'runs/atg_e6_a1_20261215/check'
out.mkdir(exist_ok=True,parents=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,cwd,name):
    print("running",name,flush=True)
    v=subprocess.run(list(map(str,args)),cwd=cwd,encoding='utf8',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/(name+'.log')).write_text(v.stdout,encoding='utf8')
    if v.returncode:raise RuntimeError(v.stdout[-3000:])
    return v.stdout
def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for i,j in zip(a,b):compare(i,j)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=0,abs_tol=2e-7),(a,b)
    else:assert a==b,(a,b)

def proofs(cache):
    lines="\n".join(x.read_text() for x in [lean/'ATG6A1.lean',*sorted((lean/'ATG6A1').glob('*.lean'))])
    assert not re.search(r'\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern)\b',lines)
    public=re.findall(r'^theorem (\w+)',lines,re.M)
    if cache:
        mods=sorted(set(re.findall(r'^public import (Mathlib\.[\w.]+)',lines,re.M)))
        run(['lake','exe','cache','get',*mods],lean,'cache')
    print(run(['lake','env','lean','--version'],lean,'version').strip())
    print(run(['lake','build','ATG6A1'],lean,'build')[-430:])
    audit=run(['lake','env','lean','Audit.lean'],lean,'audit')
    seen={}
    for name,ax in re.findall(r"'ATG6A1\.(\w+)' depends on axioms: \[([^\]]*)\]",audit):
        values=set(re.split(r',\s*',ax))
        assert values.issubset({'propext','Classical.choice','Quot.sound'})
        seen[name]=sorted(values)
    for name in re.findall(r"'ATG6A1\.(\w+)' does not depend on any axioms",audit):
        seen[name]=[]
    assert len(seen)==len(public)==33 and set(seen)==set(public)
    print("verified",len(seen),"Lean theorems")
    return seen
def main():
    if not __debug__: raise RuntimeError("Assertions must be enabled.")
    cli=argparse.ArgumentParser()
    cli.add_argument('--archive',type=Path,default=None)
    cli.add_argument('--get-cache',action='store_true')
    cli.add_argument('--pdf',action='store_true')
    cli.add_argument('--no-lean',action='store_true')
    args=cli.parse_args()
    if (root/'A1-BUNDLE.md').is_file():
        entries=(root/'SHA256SUMS').read_text().splitlines()
        for e in entries:
            h,n=e.split('  ',1)
            assert sha(root/n)==h,n
        print(len(entries),"files verified")
    expected=json.loads((doc/'reference.json').read_text())
    assert sha(doc/'trace_plan.md')==expected['plan_sha256']
    summary={}
    jobs=[('finite','verify.py',[]),('extra','extra.py',[]),('rectangle','rectangle.py',[])]
    if args.archive:
        folder=args.archive.resolve()
        assert sha(folder/'ctx.txt')==expected['offline']['ctx_hash']
        for s in expected['offline']['streams']:
            p=folder/'windows'/s['key']
            for ext in ('ev','rbsp'):assert sha(p.with_suffix('.'+ext))==s[ext],p
        jobs.append(('offline','trace_check.py',[folder]))
    else:
        print("SKIP offline records: no --archive supplied")
        summary["offline"]="skipped"
    for name,file,opts in jobs:
        target=out/(name+'.json')
        run([sys.executable,'-B',here/file,*opts,target],root,name)
        compare(expected[name],json.loads(target.read_text()))
        summary[name]="passed"
    if not args.no_lean:summary['lean']=proofs(args.get_cache)
    if args.pdf:
        progress=run([sys.executable,'-B',here/'render.py',out/'PDF'],root,'render')
        print(progress)
        summary['pdf']='generated'
    (out/'checks.json').write_text(json.dumps(summary,indent=2)+'\n')
    print("completed",list(summary), "in",out)
if __name__=="__main__":main()
