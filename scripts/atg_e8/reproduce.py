#!/usr/bin/env python3
"""Optional local E8 experiment reconstruction from the specified existing archives.
No source file is rewritten, no encoder is built and no queue is used.
Requires the HHI workspace at the baseline source revision or its docs-only child.
"""
from pathlib import Path
import os,sys,json,csv,subprocess,argparse,shutil,math
from freeze import lock,names,digest
from streams import extract,prefix
from native import check,signal
from build_probe import build
from summarize import make
from frontier import analyze as frontier
from mechanism import analyze
from audit import run as old_check
T=Path(__file__).resolve().parent
ROOT=T.parents[1]
DOC=ROOT/'docs/experiments/atg_e8'
REF=DOC/'tables'
def execute(*args):
    print('+',' '.join(map(str,args)),flush=True)
    subprocess.run(list(map(str,args)),check=True)

def same(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:same(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):same(x,y)
    elif a!=b:
        assert math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-7),(a,b)
def verify_tables(dest):
    for p in sorted(REF.glob('*')):
        t=dest/p.name
        if p.suffix=='.json':same(json.loads(p.read_text()),json.loads(t.read_text()))
        if p.suffix=='.csv':same(list(csv.DictReader(p.open())),list(csv.DictReader(t.open())))
        print("matched",p.name,flush=True)
def full(src,e4,inbox,out,bld,train):
    a=e4/'runs/atg_e4_20261214'
    frozen=ROOT/'models'
    if not (frozen/'lock.json').is_file():frozen=ROOT/'runs/atg_e8_20261215'
    lock(frozen)
    if out.exists() and list(out.iterdir()):raise ValueError("Use a new empty verification directory.")
    out.mkdir(exist_ok=True,parents=True)
    for f in [*names,'base']:
        if f in ('base','current','e41','emptyC','emptyE') or not train:shutil.copyfile(frozen/(f+'.tbl'),out/(f+'.tbl'))
    if not bld:
        bld=out/'build'
        execute('cmake','-S',src,'-B',bld,'-G','Unix Makefiles','-DCMAKE_BUILD_TYPE=Release',
                '-DNX2_TOPLEVEL_OUTPUT_DIRS=OFF','-DNX2_ENABLE_LINK_TIME_OPT=OFF','-DCMAKE_EXPORT_COMPILE_COMMANDS=ON')
        execute('cmake','--build',bld,'--target','DecoderApp','-j','2')
    build(src,bld,out/'observed',False);build(src,bld,out/'live',True)
    extract(out,a,inbox,'develop')
    if train:
        execute('g++','-std=c++17','-O3',T/'learn.cpp','-o',out/'learn')
        (out/'specs-all.txt').write_text((T/'specs.txt').read_text()+(T/'controls.txt').read_text())
        execute(out/'learn',out,out/'specs-all.txt')
        s=(out/'joined.tbl').read_text()
        assert s.startswith('1 ')
        (out/'e8.tbl').write_text('3'+s[1:])
    else:shutil.copyfile(frozen/'fields.tsv',out/'fields.tsv')
    lock(out)
    assert digest(out/'lock.json')==digest(frozen/'lock.json')
    for binname in ['score','frontier']:
        execute('g++','-std=c++17','-O3',T/(binname+'.cpp'),'-o',out/binname)
    execute(out/'score',out,'develop','strength',*names)
    extract(out,a,inbox,'confirm')
    text=(out/'confirm.txt').read_text().splitlines()
    (out/'hold.txt').write_text(''.join(s+'\n' for s in text if s.startswith(('test ','move '))))
    execute(out/'score',out,'hold','evaluation',*['+'+n if n in ('e41','e8') else n for n in names])
    check(out,'hold','evaluation',a,['e41','e8'])
    for row in json.loads((out/'evaluation/native.json').read_text()):
        if row['model']=='e41':
            h=row['case']
            assert prefix((a/'verified/CE/d4'/h/'test.bin').read_bytes(),8)==signal((out/'evaluation'/h/'e41/trial.bin').read_bytes(),0xe414)
    # All further steps are descriptive, never alter a frozen predictor.
    old_check(e4,out)
    analyze(out,a)
    execute(out/'frontier',out);frontier(out)
    execute(sys.executable,'-B',T/'contrast.py',out)
    make(out)
    execute(sys.executable,'-B',T/'finite.py',out/'small/finite.json')
    verify_tables(out/'small')
if __name__=='__main__':
    if not __debug__:raise ValueError('enable assertions')
    ap=argparse.ArgumentParser()
    for x in ('source','e4','inbox','out'):ap.add_argument('--'+x,type=Path,required=True)
    ap.add_argument('--existing-build',type=Path)
    ap.add_argument('--refit',action='store_true')
    v=ap.parse_args()
    full(v.source.resolve(),v.e4.resolve(),v.inbox.resolve(),v.out.resolve(),
         v.existing_build.resolve() if v.existing_build else None, v.refit)
