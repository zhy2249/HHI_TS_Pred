#!/usr/bin/env python3
"""Verify an E8 release. Only user-supplied existing archives are replayed."""
from pathlib import Path
import sys,math,csv,shutil,json,re,hashlib,subprocess,argparse

here=Path(__file__).resolve().parent
root=here.parents[1]
lean=root/'lean/ATG8'
doc=root/'docs/experiments/atg_e8'
out=root/'runs/atg_e8_20261215/check'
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
    lines="\n".join(x.read_text() for x in [lean/'ATG8.lean',*sorted((lean/'ATG8').glob('*.lean'))])
    assert not re.search(r'\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern)\b',lines)
    public=re.findall(r'^theorem (\w+)',lines,re.M)
    if cache:
        mods=sorted(set(re.findall(r'^public import (Mathlib\.[\w.]+)',lines,re.M)))
        run(['lake','exe','cache','get',*mods],lean,'cache')
    print(run(['lake','env','lean','--version'],lean,'version').strip())
    print(run(['lake','build','ATG8'],lean,'build')[-430:])
    audit=run(['lake','env','lean','Audit.lean'],lean,'audit')
    seen={}
    for name,ax in re.findall(r"'ATG8\.(\w+)' depends on axioms: \[([^\]]*)\]",audit):
        values=set(re.split(r',\s*',ax))
        assert values.issubset({'propext','Classical.choice','Quot.sound'})
        seen[name]=sorted(values)
    for name in re.findall(r"'ATG8\.(\w+)' does not depend on any axioms",audit):
        seen[name]=[]
    assert len(seen)==len(public)==17 and set(seen)==set(public)
    print("verified",len(seen),"Lean theorems")
    return seen
def main():
    if not __debug__: raise RuntimeError("Assertions must be enabled.")
    cli=argparse.ArgumentParser()
    cli.add_argument('--get-cache',action='store_true')
    cli.add_argument('--pdf',action='store_true')
    cli.add_argument('--no-lean',action='store_true')
    args=cli.parse_args()
    if (root/'E8-BUNDLE.md').is_file():
        entries=(root/'SHA256SUMS').read_text().splitlines()
        for e in entries:
            h,n=e.split('  ',1)
            assert sha(root/n)==h,n
        print(len(entries),"files verified")
    from freeze import lock
    from summarize import compact
    modeldir=root/'models'
    if not (modeldir/'lock.json').is_file():modeldir=root/'runs/atg_e8_20261215'
    ref=doc/'tables'
    expected=json.loads((ref/'report.json').read_text())
    lock(modeldir)
    assert json.loads((modeldir/'lock.json').read_text())==expected['identity']
    shutil.copyfile(modeldir/'e8.tbl',out/'e8.tbl')
    assert compact(out)==expected['storage']
    run([sys.executable,'-B',here/'finite.py',out/'finite.json'],root,'finite')
    compare(json.loads((ref/'finite.json').read_text()),json.loads((out/'finite.json').read_text()))
    points=list(csv.DictReader((ref/'points.csv').open()))
    pools=list(csv.DictReader((ref/'totals.csv').open()))
    assert len(points)==14
    for row in pools:
        selected=[x for x in points if row['group'] in ['combined',x['role'],x['cls'],x['qp']]]
        assert int(row['points'])==len(selected)
        n,a,b=[sum(int(x[tag]) for x in selected) for tag in ('bits','e41_bits','e8_bits')]
        assert [n,n-a,n-b,a-b]==[int(row[tag]) for tag in ('bits','e41','e8','inc')]
        for key,rate in [('pooled41',100*(n-a)/n),('pooled8',100*(n-b)/n),('pooledInc',100*(a-b)/a)]:
            assert abs(float(row[key])-rate)<1.e-7
    for row in csv.DictReader((ref/'prices.csv').open()):
        assert int(row['shifts'])+int(row['pad'])==int(row['rbsp'])
        assert int(row['first'])+int(row['tail'])==int(row['rbsp'])
        assert abs(float(row['regular_interval_save'])+float(row['termination'])-int(row['shifts']))<1.e-4
    summary=dict(finite='passed',tables='passed',compact='passed',archive='not run by this command')
    print('Finite calculations, reference tables, frozen parameters and compact table verified')
    if not args.no_lean:summary['lean']=proofs(args.get_cache)
    if args.pdf:
        progress=run([sys.executable,'-B',here/'render.py',out/'PDF'],root,'render')
        print(progress)
        summary['pdf']='generated'
    (out/'checks.json').write_text(json.dumps(summary,indent=2)+'\n')
    print("completed",list(summary), "in",out)
if __name__=="__main__":main()
