"""Replay identical signed TUs through both native sides and compare every non-gt1 bin."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import shlex
import subprocess

from native import ROOT,RAW,PARENT,sha
from window_batch import MODES,PRICE_MODES,PARTITION_MODES

# Reuse the original native fixture's real encoder, decoder and termination checks.
# Replace only its R16-specific input guard and text reporter, before test output.
EMIT=r"""
      const int first=int(enc.lrg1CtxIdAbsTS(0,q.data(),BdpcmMode::NONE));
      constexpr char hex[]="0123456789abcdef";
      std::string flags,syntaxBins,byteString;
      const auto appendHex=[&](std::string &s,unsigned value,int n) {
        for (int j=n-1;j>=0;--j) { s.push_back(hex[(value>>(4*j))&15]); }
      };
      for (const auto &event : trace.events)
      {
        const bool isGt=event.id>=first && event.id<first+4;
        if (isGt) flags.push_back(char('0'+event.value));
        CHECK(event.id>=32767 || event.id < -1 || event.value>1,"invalid CABAC bin");
        appendHex(syntaxBins,2*(event.id+1)+(isGt ? 0 : event.value),4);
      }
      for (auto value : bits.getFifo()) { appendHex(byteString,value,2); }
      for (int n : endBudget) std::cout << n << ',';
      std::cout << ' ' << (flags.empty() ? "-" : flags) << ' ' << syntaxBins << ' ' << byteString << '\n';
      ++blocks;
    }
  }
  destroyROM();
  return blocks>0 ? 0 : 1;
}
"""


def build(args):
    folder=args.probe.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    old=subprocess.check_output(['git','show',f'{PARENT}:scripts/ts_r16/replay.cpp'],cwd=ROOT,text=True)
    begin=old.index('  CHECK(!r16(mode())')
    end=old.index('  initROM();',begin)
    stop=old.index('      binDec.finish();')+len('      binDec.finish();')
    cpp=folder/'native.cpp'
    source=old[:begin]+old[end:stop]+EMIT
    if args.price:
        # Obtain independent pre-bin prices by replaying the actual emitted
        # flags from each packet's initial probability vector.
        source=source.replace('      for (int g = 0; g <= dec.lastSubSet();', '''      Ctx initial(binDec.getCtx());
      auto &initialModels=static_cast<CtxStore<BinProbModel_Std>&>(initial);
      std::string cheaper;
      for (int g = 0; g <= dec.lastSubSet();''')
        source=source.replace('        if (isGt) flags.push_back', '''        if (isGt)
        {
          auto &model=initialModels[event.id];
          CHECK(event.cost!=model.estFracBits(event.value),"wrong pre-bin cost");
          const auto p0=model.estFracBits(0),p1=model.estFracBits(1);
          cheaper.push_back(p0<p1 ? '0' : p1<p0 ? '1' : '=');
          model.update(event.value);
        }
        if (isGt) flags.push_back''')
        source=source.replace(' << byteString <<', """ << byteString << ' ' << (cheaper.empty() ? "-" : cheaper) <<""")
    if args.grouped:
        source=source.replace('std::string flags,syntaxBins,byteString;', 'std::string flags,syntaxBins,byteString,slots;')
        source=source.replace('        if (isGt) flags.push_back', '''        if (isGt) slots.push_back(char('0'+event.id-first));
        if (isGt) flags.push_back''')
        source=source.replace('2*(event.id+1)','2*((isGt ? first : event.id)+1)')
        source=source.replace(' << byteString <<', """ << byteString << ' ' << (slots.empty() ? "-" : slots) <<""")
    cpp.write_text(source)
    build=args.build.resolve()
    flags=(build/'CMakeFiles/TsR16Replay.dir/flags.make').read_text().splitlines()
    compile_cmd=['/usr/bin/c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        compile_cmd.extend(shlex.split(next(s.split('=',1)[1] for s in flags if s.startswith(k+' ='))))
    libs=[build/f'lib/lib{k}Lib.a' for k in ('Encoder','Decoder','Common')]
    target=folder/'native'
    subprocess.run([*compile_cmd,cpp,*libs,'-o',target],check=True,cwd=build)
    identity=dict(scaffold=PARENT,harness=sha(cpp),libraries={p.name:sha(p) for p in libs},binary=sha(target))
    (folder/'build.json').write_text(json.dumps(identity,indent=2)+'\n')


def actual(records):
    original,proposed,classes='','',''
    for line in records:
        if line.startswith('@R17E '):
            e=line.split()
            original+=e[5]
            proposed+=e[7]
            classes+=e[4]
        if line.startswith('@R17TU '):
            parts=line.split()
            poc,c,w,h=map(int,parts[1:5])
            q=parts[8+w*h:]
            if len(q)!=w*h:raise ValueError('original TU')
            yield (w,h,c,int(poc==0),q,original or '-',proposed or '-',classes)
            original,proposed,classes='','',''
    if original:raise ValueError('incomplete native record')


def fixtures(args):
    rows,expected=[],[]
    with (args.points/'per_point.csv').open() as f:
        for r in csv.DictReader(f):
            log=args.traces/f"{r['sequence']}_{r['qp']}.log"
            if sha(log)!=r['log_sha256']:raise ValueError('different Current trace')
            with log.open() as src:
                for w,h,c,intra,q,old,new,classes in actual(src):
                    rows.append(' '.join(map(str,(w,h,c,r['qp'],1,0,0,1,intra,intra,*q))))
                    expected.append((old,new,False,classes))
    count=len(rows)
    rng=random.Random(17001)
    for w in (2,4,8,16,32):
        for h in (2,4,8,16,32):
            for c in range(3):
                for bd in (0,1,2):
                    q=[rng.choice([0,-32768,32767,1,-1,2,-2,3,5,-7]) for _ in range(w*h)]
                    q[0]=32767
                    rows.append(' '.join(map(str,(w,h,c,27,1+(c+bd)%4,bd,0,1,1,1,*q))))
                    expected.append((None,None,bd!=0,None))
    return '\n'.join(rows)+'\n',expected,count


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    identity=json.loads((args.probe/'build.json').read_text())
    binary=args.probe/'native'
    if sha(binary)!=identity['binary']:raise ValueError('wrong native runner')
    payload,expected,original=fixtures(args)
    baseline=None
    records={}
    modes=('current',*PRICE_MODES) if args.price else MODES
    if args.grouped:modes=('current',*PARTITION_MODES)
    for mode in modes:
        log=subprocess.check_output([binary],cwd=ROOT,env={**os.environ,'TS_FIXED_PREDICTOR':mode},input=payload,text=True)
        rows=[row.split() for row in log.splitlines()]
        if len(rows)!=len(expected):raise ValueError('wrong TU count')
        syntax=mode in modes[1:3]
        if baseline is None:baseline=rows
        changed=0
        for i,((old,new,bd,classes),ref,row) in enumerate(zip(expected,baseline,rows)):
            if len(row)!=4+int(args.price or args.grouped) or row[0]!=ref[0] or row[2]!=ref[2]:
                raise ValueError(f'budget, context indices or other coded bins changed at {i}')
            if args.grouped and syntax and classes:
                expected_slots=''.join('2' if n=='1' and d!='0' else n for n,d in zip(ref[4],classes))
                if len(row[4])!=len(classes) or row[4]!=expected_slots:
                    raise ValueError(f'wrong native conditional context {i}')
            if args.price and classes:
                if len(row[4])!=len(classes):raise ValueError('missing isolated prices')
                new=''.join(str(int(bit)^int((tag,cheap) in (('0','1'),('2','0'))))
                            for bit,tag,cheap in zip(old,classes,row[4]))
            if old is not None and row[1]!=(new if syntax else old):
                raise ValueError(f'wrong emitted amplitude bits {mode} at {i}')
            if (bd or not syntax) and row!=ref:raise ValueError('inactive syntax changed')
            changed+=int(i<original and row[3]!=ref[3])
        records[mode]=dict(physical_TU_packets_changed=changed,entire_transcript_sha256=hashlib.sha256(log.encode()).hexdigest())
    if records[modes[1]]!=records[modes[2]] or records['current']!=records[modes[3]]:
        raise ValueError('syntax-role ablation mismatch')
    if not records[modes[1]]['physical_TU_packets_changed']:raise ValueError('inactive experiment')
    with args.out.open('x') as f:
        json.dump(dict(build=identity,scope='isolated native TS packets using actual signed q and nominal-QP reset',
                       original_tus=original,boundary_tus=len(expected)-original,bdpcm_controls=sum(v[2] for v in expected),
                       input_sha256=hashlib.sha256(payload.encode()).hexdigest(),modes=records),f,indent=2)
        f.write('\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','report'))
    policies=p.add_mutually_exclusive_group()
    policies.add_argument('--price',action='store_true')
    policies.add_argument('--grouped',action='store_true')
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_r17_v1')
    p.add_argument('--probe',type=Path,default=RAW/'native_roundtrip')
    p.add_argument('--traces',type=Path,default=RAW/'current_traces')
    p.add_argument('--points',type=Path,default=ROOT/'docs/experiments/results/r17_binary/native_current')
    p.add_argument('--out',type=Path,default=ROOT/'docs/experiments/results/r17_binary/native_roundtrip.json')
    args=p.parse_args()
    (build if args.action=='build' else report)(args)
