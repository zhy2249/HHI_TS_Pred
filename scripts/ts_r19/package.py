"""Assemble or seal the end-user full-frame kit without including videos or issuing jobs."""
import argparse
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import NamedTemporaryFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ts_r19.full import BASE, CONFIG, FRAMES, ROOT, ROUND, digest, signatures, write_json

ALGORITHM='341b7e8302bb4b53d96b0aa27e435c071ef990eb'
BASE_COMMIT='d751281ccd0be522139075b43005f03fc07d824d'
RESULTS=ROOT/'docs/experiments/results/r19_owner'
SCRIPTS=['run_ts_r19_full.py','summarize_ts_r19_full.py','batch_test.py','check_bugfix_anchor.py',
         'ts_predictor_naming.py','pss_report_workbook.py','xlsm_table_fill.py','ts_fixed_analyze.py',
         'ts_fixed_workbook_analysis.py','ts_results_ledger.py','test_ts_r19_delivery.py',
         *['ts_r19/'+n for n in ('full.py','full_results.py','station.py','rebuild.py')]]


def copied(source,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists() and digest(target)==digest(source):return
    shutil.copy2(source,target)


def snapshot(stage):
    directory=stage/'source_snapshot'
    directory.mkdir(exist_ok=True,parents=True)
    archive=directory/'R19_source.tar.gz'
    patch=directory/'R19_delta.patch'
    meta=directory/'identity.json'
    if meta.exists():
        old=json.loads(meta.read_text(encoding='utf-8'))
        if (old['algorithm_commit']!=ALGORITHM or old['source_sha256']!=digest(archive) or
                old['delta_sha256']!=digest(patch)):raise ValueError('inconsistent existing source snapshot')
        return
    names=['CMakeLists.txt','COPYING','cmake','source','thirdparty','models']
    scripts=subprocess.check_output(['git','ls-tree','-r','--name-only',ALGORITHM,'scripts'],cwd=ROOT,text=True).splitlines()
    names.extend(n for n in scripts if n.endswith(('.cpp','.h','.inc','.inl')) and
                 not n.startswith(('scripts/ts_r17/','scripts/ts_r18/')))
    subprocess.run(['git','archive','--format=tar.gz','-o',archive,ALGORITHM,*names],cwd=ROOT,check=True)
    with patch.open('wb') as target:
        subprocess.run(['git','diff','--binary',BASE_COMMIT,ALGORITHM,'--','source'],cwd=ROOT,stdout=target,check=True)
    release=json.loads((RESULTS/'release.json').read_text())
    write_json(meta,dict(algorithm_commit=ALGORITHM,patch_base=BASE_COMMIT,archive=archive.name,
               source_sha256=digest(archive),delta=patch.name,delta_sha256=digest(patch),cmake_options=release['options']))


def stage_files(stage):
    snapshot(stage)
    copied(ROOT/'COPYING',stage/'COPYING')
    for n in SCRIPTS:copied(ROOT/'scripts'/n,stage/'scripts'/n)
    for n in [BASE,*[f'per-sequence/{s}.cfg' for s in FRAMES]]:
        copied(CONFIG/n,stage/'scripts/HHI测试cfg/LBeu/cfg'/n)
    for n in ('LBeu/ConfigLB.ini','JVET-hhi.xlsm'):
        copied(ROOT/'scripts/HHI测试cfg'/n,stage/'scripts/HHI测试cfg'/n)
    programs=ROOT/'bin'/ROUND
    signatures(programs)
    target=stage/'bin'/ROUND
    copied(programs/'release.json',target/'release.json')
    for role in ('Current','R19'):
        for app in ('EncoderApp','DecoderApp','parcat'):
            path=target/role/app
            if role=='R19' and app!='EncoderApp' and not path.exists():
                path.parent.mkdir(exist_ok=True,parents=True)
                os.link(target/'Current'/app,path)
            else:
                copied(programs/role/app,path)
    signatures(target)
    copied(ROOT/'docs/experiments/R19_Full_Frame_Runbook.md',stage/'README.md')
    for name in ('release.json','selection.json','proofs.json'):
        copied(RESULTS/name,stage/'qualification'/name)
    folder=RESULTS/'qualification'
    if folder.is_dir():
        for p in folder.glob('*'):
            if p.is_file():copied(p,stage/'qualification'/p.name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('stage','seal'))
    p.add_argument('--directory',type=Path,default=ROOT/'runs/ts_amp_r19/delivery')
    args=p.parse_args()
    stage=args.directory.resolve()/'HHI_R19'
    stage.mkdir(parents=True,exist_ok=True)
    stage_files(stage)
    if args.action=='stage':
        print(stage)
        return
    identity=json.loads((stage/'qualification/identity.json').read_text())
    if identity['functional_pairs']!=2 or not identity['independently_passed']:
        raise ValueError('release qualification incomplete')
    for name in ('delivery_checks.json',):
        copied(RESULTS/name,stage/'qualification'/name)
    # Caches produced by Python during preflight are not distributable inputs.
    members=sorted(p for p in stage.rglob('*') if p.is_file() and '__pycache__' not in p.parts
                   and p.suffix!='.pyc' and p.relative_to(stage).parts[0] not in ('runs','build'))
    inventory={str(p.relative_to(stage)):digest(p) for p in members if p.name!='SHA256SUMS.json'}
    write_json(stage/'SHA256SUMS.json',inventory)
    members=[p for p in members if p.name!='SHA256SUMS.json']+[stage/'SHA256SUMS.json']
    dest=args.directory.resolve().parent/'R19_full_handoff.tar.gz'
    stamp=int(subprocess.check_output(['git','show','-s','--format=%ct',ALGORITHM],cwd=ROOT,text=True))
    with NamedTemporaryFile(dir=dest.parent,delete=False) as temp:
        scratch=Path(temp.name)
        with gzip.GzipFile(filename='',mode='wb',fileobj=temp,mtime=0,compresslevel=6) as gz,tarfile.open(fileobj=gz,mode='w') as archive:
            for item in members:
                info=archive.gettarinfo(str(item),arcname=str(Path(stage.name)/item.relative_to(stage)))
                info.uid=info.gid=0;info.uname=info.gname='';info.mtime=stamp
                if info.isreg():
                    with item.open('rb') as f:archive.addfile(info,f)
                else:archive.addfile(info)
    if dest.exists() and digest(dest)!=digest(scratch):
        scratch.unlink()
        raise ValueError('a different kit already occupies the destination')
    scratch.replace(dest)
    info=dict(filename=dest.name,sha256=digest(dest),bytes=dest.stat().st_size,files=len(inventory),
              algorithm_commit=ALGORITHM,selection=5,folder=str(stage),source_archive='source_snapshot/R19_source.tar.gz')
    write_json(RESULTS/'handoff.json',info)
    print(info)


if __name__=='__main__':
    main()
