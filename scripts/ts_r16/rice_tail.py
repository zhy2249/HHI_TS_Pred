"""Check causal Rice-quotient permutations against actual EP bins and the frozen R8-17 reader."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from compile_unit import compiler_for, relink
from pps12_full import decode_checked
from results import QPS, ROOT, sha, write_csv

VERSION = '59fba81c26f06f84294193aa50f2a86e281504af'
READER = Path('source/Lib/DecoderLib/CABACReader.cpp')
PROBE = Path(__file__).with_name('rice_tail_probe.cpp').resolve()
MODE = 'r8_minimax'


def build(args):
    dest = args.raw.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    source = subprocess.check_output(['git','show',f'{VERSION}:{READER}'], cwd=ROOT,text=True)
    group = '    residual_coding_subblockTS(cctx, coeff, goRiceParam);'
    event = '      int rem  = m_binDecoder.decodeRemAbsEP(rice, COEF_REMAIN_BIN_REDUCTION, cctx.maxLog2TrDRange());'
    if source.count(group) != 1 or source.count(event) != 1:
        raise ValueError('frozen reader event changed')
    source = source.replace(group, '''    if (cctx.bdpcm() == BdpcmMode::NONE)
      { std::printf("@TAILGROUP %d %d %d %d %d %d\\n",int(compID),subSetId,cctx.lastSubSet()+1,
                    cctx.maxSubPos()-cctx.minSubPos()+1,goRiceParam,cctx.maxLog2TrDRange()); }
'''+group)
    # getNumBitsRead() omits byte refills when ENABLE_TRACING=0. Count the
    # actual native decodeBinEP/decodeBinsEP events across buffer boundaries.
    source = source.replace(event, '''      TsAudit::Native tailTrace;
      auto *previousTrace = m_binDecoder.tsAudit;
      if (!previousTrace) { m_binDecoder.tsAudit = &tailTrace; }
      const size_t before = m_binDecoder.tsAudit->events.size();
'''+event+'''
      const unsigned tailBins = unsigned(m_binDecoder.tsAudit->events.size()-before);
      m_binDecoder.tsAudit = previousTrace;
      if (cctx.bdpcm() == BdpcmMode::NONE)
        { std::printf("@TAILREM %d %d %d %d %u\\n",scanPos-firstSigPos,cutoffVal,int(tcoeff),rem,
                      tailBins); }''')
    generated = dest/READER.name
    generated.write_text(f'#line 1 "{ROOT/READER}"\n'+source)
    build_dir = args.build.resolve()
    relink(build_dir,dest,ROOT/READER,generated,['DecoderApp'])
    lib = build_dir/'lib'
    cwd,compiler = compiler_for(build_dir,ROOT/'source/Lib/EncoderLib/BinEncoder.cpp')
    subprocess.run([*compiler,PROBE,'-o',dest/'TailProbe',lib/'libEncoderLib.a',lib/'libCommonLib.a'],cwd=cwd,check=True)
    (dest/'build.json').write_text(json.dumps(dict(source=VERSION,unit=str(READER),generated_sha256=sha(generated),
        decoder_sha256=sha(dest/'DecoderApp'),evaluator_source_sha256=sha(PROBE),evaluator_sha256=sha(dest/'TailProbe'),
        encoder_lib_sha256=sha(lib/'libEncoderLib.a'),common_lib_sha256=sha(lib/'libCommonLib.a')),indent=2)+'\n')


def events(text):
    lines, components = [], []
    cg = None
    for line in text.splitlines():
        if line.startswith('@TAILGROUP '):
            comp, idx, total, size, rice, rng = map(int,line.split()[1:])
            if (comp not in (0,1,2) or not 0 <= idx < total or size < 1 or
                (idx and (cg is None or (idx-1,total,comp) != cg)) or
                (idx == 0 and cg and cg[0]+1 != cg[1])):
                raise ValueError('invalid CG sequence')
            cg = (idx,total,comp)
            last = -1
            lines.append(f'g {rice} {rng}')
        elif line.startswith('@TAILREM '):
            idx, cut, prefix, value, bits = map(int,line.split()[1:])
            if cg is None or not last < idx < size:
                raise ValueError('invalid Rice scan order')
            last = idx
            components.append(comp)
            lines.append(f'r {cut} {prefix} {value} {bits}')
    if cg is None or cg[0]+1 != cg[1]:
        raise ValueError('incomplete group list')
    return lines,components


def lean_environment():
    return {**os.environ,'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}


def report(args):
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    keys = json.loads((args.probe/'build.json').read_text())
    dec, test = args.probe/'DecoderApp', args.probe/'TailProbe'
    if sha(dec) != keys['decoder_sha256'] or sha(test) != keys['evaluator_sha256'] or sha(PROBE) != keys['evaluator_source_sha256']:
        raise ValueError('changed frozen Rice probe')
    with (args.panel/'rd_points.csv').open() as f:
        points = [r for r in csv.DictReader(f) if r['mode']==MODE]
    pairs = {(r['sequence'],int(r['qp'])) for r in points}
    if len(pairs)!=len(points) or pairs != {(s,q) for s,_ in pairs for q in QPS} or not pairs:
        raise ValueError('requires complete R8-17 curves')
    directory, env = ROOT/'lean', lean_environment()
    subprocess.run(['lake','build','TSPred.RiceTail'],cwd=directory,env=env,check=True)
    subprocess.run(['lake','env','leanchecker','TSPred.RiceTail'],cwd=directory,env=env,check=True)
    with TemporaryDirectory() as tmp:
        a=Path(tmp)/'Axioms.lean'
        names=('involutive','maps_within','preserves_zero','step_roundtrip','recovered_magnitude')
        a.write_text('import TSPred.RiceTail\n'+''.join('#print axioms TSPred.R16.RiceTail.'+n+'\n' for n in names))
        proofs=subprocess.check_output(['lake','env','lean',a],cwd=directory,env=env,text=True)
        used={s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if any('.'+n not in proofs for n in names) or not used <= {'propext','Quot.sound','Classical.choice'}:
            raise ValueError('unexpected proof dependencies')
    cmd=['lake','env','lean','--run','CheckRiceTail.lean']
    per_point,ids,by_scope=[],[],defaultdict(Counter)
    for row in points:
        seq,qp=row['sequence'],int(row['qp'])
        if row['status']!='measured' or int(row['frames'])!=int(row['md5_pocs']):
            raise ValueError('unverified source point')
        log=args.raw/f'{seq}_Q{qp}.log'
        text=decode_checked(row,dec,MODE,{},log,args.runs)
        original,comp=events(text)
        native=subprocess.run([test],input='\n'.join(original)+'\n',text=True,capture_output=True,check=True)
        data=native.stdout.splitlines()
        if len(data)!=len(original) or any(not (a==b or a.startswith(b+' ')) for a,b in zip(data,original)):
            raise ValueError('event lost or changed by native scorer')
        checked=subprocess.check_output(cmd,input=native.stdout,cwd=directory,env=env,text=True).strip()
        if checked!=f'PASS events={len(comp)} groups={len(data)-len(comp)}':
            raise ValueError('incomplete independent state replay')
        if not ids:
            bad=list(data)
            i=next(i for i,x in enumerate(bad) if x.startswith('r '))
            fields=bad[i].split()
            fields[4]=str(int(fields[4])+1)
            broken=subprocess.run(cmd,input='\n'.join([*bad[:i],' '.join(fields)])+'\n',cwd=directory,env=env,capture_output=True,text=True)
            if not broken.returncode or 'native Rice' not in broken.stderr:
                raise ValueError('corrupt observed EP length accepted')
        totals=defaultdict(Counter)
        for c,line in zip(comp,(v for v in data if v.startswith('r '))):
            cut,prefix,value,bits,one,ob,two,tb=map(int,line.split()[1:])
            for policy,encoded,after in (('previous',one,ob),('repeated',two,tb)):
                t=totals[policy,c,cut]
                t.update(events=1,changed=int(value!=encoded),shorter=int(after<bits),longer=int(after>bits),
                         original_bins=bits,mapped_bins=after,delta_bins=after-bits)
        for (policy,c,cut),t in sorted(totals.items()):
            per_point.append(dict(sequence=seq,qp=qp,policy=policy,component='YUV'[c],cutoff=cut,**t))
            by_scope[seq,policy,cut].update(t)
            by_scope[seq,policy,'all'].update(t)
        ids.append(dict(sequence=seq,qp=qp,frames=int(row['frames']),events=len(comp),groups=len(data)-len(comp),
                        stream_sha256=row['stream_sha'],log_sha256=sha(log),lean=checked))
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',per_point)
    write_csv(args.out/'per_sequence.csv',[dict(sequence=s,policy=p,cutoff=cut,**v) for (s,p,cut),v in by_scope.items()])
    (args.out/'identity.json').write_text(json.dumps(dict(probe=keys,panel_sha256=sha(args.panel/'rd_points.csv'),
        scope='fixed parent q, native measured EP bins, exact two causal remainder permutations',negative_length='rejected',
        proofs=proofs.splitlines(),points=ids),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','verify'))
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pps_r8_clean')
    p.add_argument('--probe',type=Path)
    p.add_argument('--panel',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    args=p.parse_args()
    if args.action=='build':
        return build(args)
    if not all((args.probe,args.panel,args.out)):
        p.error('verify requires a probe, panel and output directory')
    args.probe=args.probe.resolve()
    report(args)


if __name__=='__main__':
    main()
