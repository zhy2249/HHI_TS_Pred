"""Measure the real two-window model before and after every Current gt1 and replay three probability paths."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess

from verify import verify_theorems,ENV,LEAN
from native import RAW,ROOT,PARENT,UNIT,points,replay,sha,write_csv
from compile_unit import relink

HOOK = """      const auto &live = static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[gt1CtxId];
      const auto before = live;
      gt1Flag = m_binDecoder.decodeBin(gt1CtxId);
      std::printf("@R17MODEL %u %u %d %d %d %d %d %d %d %d %d %d %d %d\\n",gt1CtxId,gt1Flag,
                  int(before.getState().first),int(before.getState().second),
                  int(before.getStateUsed().first),int(before.getStateUsed().second),
                  int(before.getWinSizes()),int(before.getAdaptRateWeight()),
                  int(before.getAdaptRateOffset(0)),int(before.getAdaptRateOffset(1)),
                  int(live.getState().first),int(live.getState().second),
                  int(live.getStateUsed().first),int(live.getStateUsed().second));"""


def build(args):
    folder=args.probe.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    src=subprocess.check_output(['git','show',f'{PARENT}:{UNIT}'],cwd=ROOT,text=True)
    site='      gt1Flag                 = m_binDecoder.decodeBin(gt1CtxId);'
    if src.count(site)!=1: raise ValueError('wrong native price hook')
    generated=folder/UNIT.name
    generated.write_text(f'#line 1 "{ROOT/UNIT}"\n'+src.replace(site,HOOK))
    relink(args.build.resolve(),folder,ROOT/UNIT,generated,['DecoderApp'])
    info=dict(source=PARENT,generated=sha(generated),decoder=sha(folder/'DecoderApp'))
    (folder/'build.json').write_text(json.dumps(info,indent=2)+'\n')


def table():
    src=ROOT/'source/Lib/CommonLib/Contexts.cpp'
    declaration='const BinFracBits ProbModelTables::m_binFracBits[512] = {'
    data=src.read_text().split(declaration)[1].split('};',1)[0]
    values=re.findall(r'\{\s*\{\s*(\d+)\s*,\s*(\d+)\s*\}\s*\}',data)
    if len(values)!=512:raise ValueError('wrong native Q15 table')
    return ' '.join(v for pair in values for v in pair)


def replay_rows(name,live):
    refs=[]
    base=ROOT/'docs/experiments/results/r17_binary'
    for label,folder in (('native_current','current_traces'),('price_current','price_traces')):
        with (base/label/'per_point.csv').open() as f:
            row=next(r for r in csv.DictReader(f) if name==f"{r['sequence']}_{r['qp']}.log")
        source=RAW/folder/name
        if sha(source)!=row['log_sha256']:raise ValueError('changed original hypothetical trajectory')
        refs.append([s.split()[1:] for s in source.read_text().splitlines() if s.startswith('@R17E ')])
    rows=[table()]
    raw=[s.split()[1:] for s in live.splitlines() if s.startswith('@R17MODEL ')]
    if len(raw)!=len(refs[0]) or len(raw)!=len(refs[1]):raise ValueError('event count')
    for native,a,b in zip(raw,*refs):
        if a[1]!=native[0] or a[4]!=native[1] or a[:6]!=b[:6] or a[7:9]!=b[7:9] or a[11:]!=b[11:]:
            raise ValueError('nonmatching coefficient decision')
        rows.append(' '.join([*native,a[3],*a[12:14],*a[7:9],a[6],*a[9:11],b[6],*b[9:11]]))
    return rows


def report(args):
    identity=json.loads((args.probe/'build.json').read_text())
    decoder=args.probe.resolve()/'DecoderApp'
    if identity['decoder']!=sha(decoder):raise ValueError('changed native model observer')
    args.raw.mkdir(parents=True,exist_ok=True)
    out=[];negative=None
    if args.action=='report':
        if args.out.exists():raise FileExistsError(args.out)
        proofs=verify_theorems('TSPred.PrefixProbability','TSPred.R17.PrefixProbability',
                                ['update_bound','index_bound','price_synchrony'])
    for row in points():
        path=args.raw/f"{row['sequence']}_{row['qp']}.log"
        live=replay(row,decoder,path)
        rows=replay_rows(path.name,live)
        if args.action=='capture':
            print(path.name,len(rows)-1,flush=True)
            continue
        def check(data):
            return subprocess.run(['lake','env','lean','--run','CheckPrefixProbability.lean'],cwd=LEAN,env=ENV,
                                  text=True,input='\n'.join(data)+'\n',capture_output=True)
        verified=check(rows)
        if verified.returncode or not verified.stdout.startswith(f'PASS {len(rows)-1} '):
            raise ValueError(verified.stdout+verified.stderr)
        if negative is None and len(rows)>1:
            wrong=rows[1].split()
            wrong[10]=str(int(wrong[10])^1)
            failed=check([rows[0],' '.join(wrong)])
            if not failed.returncode or 'native probability update' not in failed.stderr:
                raise ValueError('altered post-state was accepted')
            negative='rejected'
        out.append(dict(sequence=row['sequence'],qp=row['qp'],frames=row['frames'],bins=len(rows)-1,
                        trace_sha256=sha(path),verification=verified.stdout.strip()))
        print(path.name,verified.stdout.strip(),flush=True)
    if args.action=='report':
        args.out.mkdir(parents=True)
        write_csv(args.out/'per_point.csv',out)
        result=dict(probe=identity,table_source=sha(ROOT/'source/Lib/CommonLib/Contexts.cpp'),
                    proof=proofs,altered_state=negative,bins=sum(r['bins'] for r in out))
        (args.out/'identity.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','capture','report'))
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_suffix_off12')
    p.add_argument('--probe',type=Path,default=RAW/'probability_observer')
    p.add_argument('--raw',type=Path,default=RAW/'probability_traces')
    p.add_argument('--out',type=Path,default=ROOT/'docs/experiments/results/r17_binary/probability')
    args=p.parse_args()
    (build if args.action=='build' else report)(args)
