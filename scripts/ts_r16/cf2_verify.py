"""Compare the production encoder helper with the reader's actual two-pass boundaries and Lean."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from quant_budget_streams import build as build_reader
from results import EXTRA_RUNTIME, ROOT, pictures, sha, write_csv

HEADER = ROOT/'source/Lib/CommonLib/TsR16QuantBudget.h'
HEADER_COMMIT = '77e6d7a67e5af1ba58268627fb0f56ad44e25a9d'
ORIGINAL_READER = 'e84421e7c2a8cd274faff2b1d3968521422c600dec914180e1856766cc216912'


def frozen_header(commit=HEADER_COMMIT):
    return subprocess.check_output(['git','show',f'{commit}:{HEADER.relative_to(ROOT)}'],cwd=ROOT)


def frozen_build(args):
    contents=frozen_header()
    def snapshot(source):
        local=args.raw/'CommonLib'/HEADER.name
        local.parent.mkdir()
        local.write_bytes(contents)
        return inject(source)
    build_reader(args,snapshot)



def inject(s):
    patches = [
        ('#include "CommonLib/TsRateReplay.h"', '''#include "CommonLib/TsRateReplay.h"
#define JVET_BJUT_TS_R16_RDOQ_CF2 1
#include "CommonLib/TsR16QuantBudget.h"
static thread_local int cf2FirstEnd = -1, cf2SecondEnd = -1;'''),
        ('  cctx.remRegBins               = maxCtxBins;', '''  cctx.remRegBins               = maxCtxBins;
  TsFixedPrediction::R16QuantBudget budget(maxCtxBins);
  int estimated = maxCtxBins;'''),
        ('    const int budgetIn = cctx.remRegBins;', '''    const int budgetIn = cctx.remRegBins;
    cf2FirstEnd = cf2SecondEnd = -1;
    budget.beginGroup();'''),
        ('      const int first = cctx.minSubPos(), last = cctx.maxSubPos();', '''      const int first = cctx.minSubPos(), last = cctx.maxSubPos();
      const int estimateIn = estimated;
      const bool sig = cctx.isSigGroup();
      bool seen = false;
      std::string mask;'''),
        ('        std::printf(" %d",rank);', '''        std::printf(" %d",rank);
        const bool certified = sig && budget.correctBypass(estimated);
        mask.push_back(certified ? '1' : '0');
        const bool inferred = !seen && s == last;
        if (budget.firstPassActive()) { budget.accept(rank,inferred); }
        if (estimated >= 4)
        {
          const int gtx = estimated >= 8 ? std::min(4,rank/2) : 0;
          estimated -= int(!inferred) + int(rank != 0)*(2+int(rank>1)) + gtx;
        }
        seen |= rank != 0;'''),
        ('      std::printf("\\n");\n    }\n    if(m_binDecoder.tsAudit)', '''      std::printf("\\n");
      if (!sig) { estimated = estimateIn; }
      budget.finishGroup(sig);
      std::printf("@R16CF2MASK %d %d %d %s\\n",estimateIn, std::max(0,cf2FirstEnd-first+1),
                  std::max(0,cf2SecondEnd-first+1),mask.c_str());
    }
    if(m_binDecoder.tsAudit)'''),
        ('  //===== 3rd PASS: Go-rice codes =====','''  cf2FirstEnd = lastScanPosPass1;
  cf2SecondEnd = lastScanPosPass2;
  //===== 3rd PASS: Go-rice codes =====''')]
    for original,replacement in patches:
        if s.count(original)!=1:
            raise ValueError(f'nonunique native hook {original!r}')
        s=s.replace(original,replacement)
    return s


def trace(text):
    counts=Counter()
    records=[]
    group=None
    for line in text.splitlines():
        if line.startswith('@R16QBSEL '):
            if group is not None:
                raise ValueError('missing native certification mask')
            _,cg,groups,b,bo,n,*ms=map(int,line.split()[1:])
            if len(ms)!=n:
                raise ValueError('truncated native levels')
            group=b,bo,n,ms
        elif line.startswith('@R16CF2MASK '):
            if group is None:
                raise ValueError('missing native CG')
            b,bo,n,ms=group
            _,est,p1,p2,mask=line.split()
            if len(mask)!=n or set(mask)-set('01'):
                raise ValueError('invalid production mask')
            counts['groups']+=1
            counts['positions']+=n
            counts['certified']+=mask.count('1')
            counts['certified_nonzero']+=sum(c=='1' and m>0 for c,m in zip(mask,ms))
            counts['certified_rank_above_one']+=sum(c=='1' and m>1 for c,m in zip(mask,ms))
            records.append(' '.join(map(str,(mask,est,b,bo,n,p1,p2,*ms))))
            group=None
    if group is not None or not records:
        raise ValueError('incomplete CF2 capture')
    return counts,records


def verify(args):
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    ident=json.loads((args.probe/'build.json').read_text())
    dec=args.probe/'DecoderApp'
    if sha(dec)!=ident['decoder_sha256']:
        raise ValueError('incorrect CF2 observer')
    original=frozen_header()
    local=args.probe/'CommonLib'/HEADER.name
    if local.exists():
        if local.read_bytes()!=original:
            raise ValueError('probe did not use the frozen production helper')
    elif ident['decoder_sha256']!=ORIGINAL_READER:
        raise ValueError('missing frozen dependency for this observer')

    lean=ROOT/'lean'
    env={**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    module='TSPred.CertifiedCF2'
    cmd=['lake','env','lean','--run','CheckCertifiedCF2.lean']
    subprocess.run(['lake','build',module],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',module],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as tmp:
        proof=Path(tmp)/'Axioms.lean'
        names=['certified_cut','next_group','rollback']
        proof.write_text('import '+module+'\n'+''.join('#print axioms TSPred.R16.CertifiedCF2.'+n+'\n' for n in names))
        axioms=subprocess.check_output(['lake','env','lean',proof],cwd=lean,env=env,text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',axioms) for s in g.split(',')}
        if not used <= {'propext','Quot.sound','Classical.choice'} or any('.'+n not in axioms for n in names):
            raise ValueError('unexpected proof dependency')
    with (args.panel/'rd_points.csv').open() as f:
        points=[r for r in csv.DictReader(f) if r['mode'] in args.modes]
    if not points or {r['mode'] for r in points}!=set(args.modes):
        raise ValueError('required syntax modes missing')
    by_point, details, totals = [],[],defaultdict(Counter)
    for row in points:
        seq,mode,qp,n=row['sequence'],row['mode'],int(row['qp']),int(row['frames'])
        runtime=EXTRA_RUNTIME.get(mode,mode)
        stem=args.runs/row['result']
        stream=stem.with_suffix('.bin')
        if sha(stream)!=row['stream_sha'] or sha(stem.with_suffix('.encode.log'))!=row['encode_log_sha']:
            raise ValueError('archived stream or log changed')
        log=args.raw/(mode+'_'+stem.name+'.log')
        if not log.exists():
            temp=log.with_suffix('.partial')
            with temp.open('w') as f:
                subprocess.run([dec,'-b',stream,'-dph','1','-o',''],cwd=ROOT,env={**env,'TS_FIXED_PREDICTOR':runtime},
                               stdout=f,stderr=subprocess.STDOUT,check=True)
            temp.rename(log)
        text=log.read_text()
        if pictures(text,n,True)!=pictures(stem.with_suffix('.encode.log').read_text(),n,False) or f'TS_FIXED_PREDICTOR={runtime};' not in text:
            raise ValueError('observer readback mismatch')
        counts,records=trace(text)
        expected='PASS groups={} certified={}'.format(counts['groups'],counts['certified'])
        result=subprocess.check_output(cmd,cwd=lean,env=env,text=True,input='\n'.join(records)+'\n').strip()
        if result!=expected:
            raise ValueError('Lean count mismatch')
        by_point.append(dict(sequence=seq,mode=mode,qp=qp,**counts))
        totals[seq,mode].update(counts)
        details.append(dict(sequence=seq,mode=mode,qp=qp,frames=n,stream_sha256=sha(stream),log_sha256=sha(log),checked=result))
    wrong=records[0].split()
    wrong[0]=('0' if wrong[0][0]=='1' else '1')+wrong[0][1:]
    bad=subprocess.run(cmd,cwd=lean,env=env,text=True,input=' '.join(wrong)+'\n',capture_output=True)
    if not bad.returncode or 'CF2 certificate' not in bad.stderr:
        raise ValueError('corrupt native mask accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',by_point)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,mode=m,**c) for (s,m),c in sorted(totals.items())])
    (args.out/'identity.json').write_text(json.dumps(dict(observer=ident,helper_sha256=hashlib.sha256(original).hexdigest(),proofs=axioms.splitlines(),
        scope='transmitted q, actual reader pass ends, production prefix helper, regular and bypass branches',corrupt_mask='rejected',
        points=details),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='part',required=True)
    build=sub.add_parser('build')
    build.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pps_r8_clean')
    test=sub.add_parser('verify')
    test.add_argument('--probe',type=Path,required=True)
    test.add_argument('--panel',type=Path,required=True)
    test.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    test.add_argument('--out',type=Path,required=True)
    test.add_argument('--modes',nargs='+',default=['current','r8_minimax'])
    for part in (build,test):
        part.add_argument('--raw',type=Path,required=True)
    args=p.parse_args()
    args.raw=args.raw.resolve()
    if args.part=='build':
        return frozen_build(args)
    args.probe=args.probe.resolve()
    verify(args)


if __name__=='__main__':
    main()
