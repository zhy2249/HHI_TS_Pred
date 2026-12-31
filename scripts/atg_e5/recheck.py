#!/usr/bin/env python3
"""Reproduce finite checks, build the Lean library and check every public theorem."""
import argparse, hashlib, json, math, os, re, subprocess, sys
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
lean=root/"lean/ATG5"
reports=root/"docs/experiments/atg_e5"
out=root/"runs/atg_e5_20261215/recheck"
out.mkdir(parents=True,exist_ok=True)

def run(cmd, work=root, log=None):
    print("+"," ".join(map(str,cmd)),flush=True)
    ret=subprocess.run(list(map(str,cmd)),cwd=work,encoding="utf-8",
                       stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if log:
        (out/log).write_text(ret.stdout,encoding="utf-8")
    if ret.returncode:
        raise SystemExit(ret.stdout[-4000:])
    return ret.stdout

def compare(a,b):
    if isinstance(a,float):
        if not math.isclose(a,b,abs_tol=2e-8,rel_tol=0):
            raise ValueError((a,b))
    elif isinstance(a,list):
        if len(a)!=len(b): raise ValueError("array lengths differ")
        for x,y in zip(a,b): compare(x,y)
    elif isinstance(a,dict):
        if a.keys()!=b.keys(): raise ValueError("different keys")
        for k in a: compare(a[k],b[k])
    elif a!=b:
        raise ValueError((a,b))

def manifest():
    index=root/"SHA256SUMS"
    if not index.is_file() or not (root/"ATG5-BUNDLE.md").exists(): return
    names=[]
    for row in index.read_text(encoding="utf-8").splitlines():
        h,name=row.split("  ",1)
        path=root/name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError("Checksum mismatch: "+name)
        names.append(name)
    print("Verified",len(names),"files")

def machine(cache):
    files=sorted((lean/"ATG5").glob("*.lean"))
    code="\n".join(p.read_text(encoding="utf-8") for p in files+[lean/"ATG5.lean"])
    forbidden=r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by|extern)\b"
    if re.search(forbidden,code):
        raise ValueError("Check proof scripts for unapproved declarations")
    public=re.findall(r"^theorem (\w+)",code,re.M)
    if cache:
        modules=sorted(set(re.findall(r"^public import (Mathlib\.[\w.]+)",code,re.M)))
        run(["lake","exe","cache","get"]+modules,lean,"cache.log")
    print(run(["lake","env","lean","--version"],lean).strip())
    print(run(["lake","build","ATG5"],lean,"build.log").strip()[-300:])
    lines=run(["lake","env","lean","Audit.lean"],lean,"audit.log")
    checked={}
    for name,deps in re.findall(r"'ATG5\.(\w+)' depends on axioms: \[([^\]]*)\]",lines):
        axioms=set(re.split(r",\s*",deps))
        if not axioms.issubset({"propext","Classical.choice","Quot.sound"}):
            raise ValueError(name+": "+deps)
        checked[name]=sorted(axioms)
    if not public or len(checked)!=len(public) or set(checked)!=set(public):
        raise ValueError("Unverified declarations: "+str(set(public)^set(checked)))
    print("Axioms verified for",len(checked),"public theorems")
    return checked

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--get-cache",action="store_true")
    parser.add_argument("--pdf",action="store_true")
    parser.add_argument("--numbers-only",action="store_true")
    args=parser.parse_args()
    manifest()
    run([sys.executable,here/"verify.py",out/"results.json"],log="checks.log")
    now=json.loads((out/"results.json").read_text())
    compare(json.loads((reports/"reference.json").read_text()),now)
    print("Finite checks and numeric comparisons passed")
    done={"numbers":True}
    if not args.numbers_only:
        done["lean"]=machine(args.get_cache)
    if args.pdf:
        print(run([sys.executable,here/"render.py",out/"PDF"],log="render.log"))
        done["pdf"]=True
    (out/"verified_steps.json").write_text(json.dumps(done,indent=2)+"\n")
    print("Completed",list(done),"in",out)

if __name__=="__main__":
    main()
