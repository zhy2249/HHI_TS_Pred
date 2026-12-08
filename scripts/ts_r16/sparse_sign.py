"""Compare promoting a single direct neighbor with and without conditioning on its sign."""
import argparse
from collections import Counter, defaultdict, deque
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, QPS, pictures, sha, write_csv


def observations(text):
    early = deque()
    for line in text.splitlines():
        if line.startswith('@R16SIGNEARLY '):
            scan, level, other = map(int,line.split()[1:])
            early.append((scan,level,other))
        elif line.startswith('@R16SIGNFINAL '):
            data = list(map(int,line.split()[1:]))
            if len(data) != 24 or not early:
                raise ValueError('wrong native signed record')
            scan, level, other, comp, left, cut = data[:6]
            if early.popleft() != (scan,level,other):
                raise ValueError('early sign differs from finalized native coefficient')
            base, promoted, cost0, alt = data[-4:]
            same = (level < 0) == (other < 0)
            rank, chosen = (promoted, alt) if same else (base, cost0)
            checked = ' '.join(map(str,[level,other,scan,*data,rank,chosen]))
            yield (comp,left,cut,same),Counter(eligible=1,rank_hits=int(abs(level)==abs(other)),
                changes=int(rank!=base),other_rank_changes=int(promoted!=base),
                gate_minus_17_q15=chosen-cost0,always_minus_17_q15=alt-cost0),checked
    if early:
        raise ValueError('missing final signed coefficient')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--decoder',type=Path,required=True)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.raw.mkdir(exist_ok=True,parents=True)
    decoder = args.decoder.resolve()
    with (args.panel/'rd_points.csv').open() as f:
        points = [r for r in csv.DictReader(f) if r['mode']=='r8_minimax']
    seen = {(r['sequence'],int(r['qp'])) for r in points}
    names = sorted({s for s,q in seen})
    if not names or len(seen)!=len(points) or seen!={(s,q) for s in names for q in QPS}:
        raise ValueError('complete real four-QP control required')
    env = {**os.environ,'TS_FIXED_PREDICTOR':'r8_minimax','TS_R16_SPARSE_SIGN':'1'}
    byseq, cells, captures, transcript = defaultdict(Counter), defaultdict(Counter), [], []
    for row in points:
        seq, qp, frames = row['sequence'], int(row['qp']), int(row['frames'])
        stem = args.runs/row['result']
        stream, enc = stem.with_suffix('.bin').resolve(), stem.with_suffix('.encode.log')
        if row['status']!='measured' or sha(stream)!=row['stream_sha'] or sha(enc)!=row['encode_log_sha']:
            raise ValueError('changed original control')
        log = args.raw/(stem.name+'.log')
        if not log.exists():
            partial = log.with_suffix('.partial')
            with partial.open('w') as f:
                subprocess.run([decoder,'-b',stream,'-dph','1','-o',''],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
            partial.rename(log)
        content = log.read_text()
        if pictures(content,frames,True)!=pictures(enc.read_text(),frames,False) or 'TS_FIXED_PREDICTOR=r8_minimax;' not in content:
            raise ValueError('native R8-17 picture or mode')
        n = 0
        for key, counts, line in observations(content):
            cells[(seq,qp,*key)].update(counts)
            byseq[seq,qp].update(counts)
            transcript.append(line)
            n += 1
        captures.append(dict(sequence=seq,qp=qp,frames=frames,cases=n,stream_sha256=sha(stream),log_sha256=sha(log)))
    source = args.raw/'transcript.txt'
    data='\n'.join(transcript)+'\n'
    if source.exists():
        if source.read_text()!=data:
            raise ValueError('existing signed transcript differs from the verified decoded logs')
    else:
        with source.open('x') as f: f.write(data)
    lean = ROOT/'lean'
    env['PATH']=str(Path.home()/'.elan/bin')+os.pathsep+env['PATH']
    module='TSPred.SparseSign'
    subprocess.run(['lake','build',module],cwd=lean,env=env,check=True)
    subprocess.run(['lake','env','leanchecker',module],cwd=lean,env=env,check=True)
    with TemporaryDirectory() as temp:
        audit=Path(temp)/'Audit.lean'
        names_proved=['baseline','sign_roundtrip','legal_rank','opposite_identity']
        audit.write_text('import '+module+'\n'+''.join('#print axioms TSPred.R8Minimax.SparseSign.'+n+'\n' for n in names_proved))
        proofs=subprocess.check_output(['lake','env','lean',audit],cwd=lean,env=env,text=True)
        deps={x.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for x in g.split(',')}
        if not deps <= {'propext','Classical.choice','Quot.sound'} or any('.'+n not in proofs for n in names_proved):
            raise ValueError('unverified proof dependency')
    cmd=['lake','env','lean','--run','CheckSparseSign.lean']
    with source.open() as f:
        checked=subprocess.check_output(cmd,cwd=lean,env=env,stdin=f,text=True).strip()
    same=sum(v['eligible'] for k,v in cells.items() if k[-1])
    if checked!=f'PASS same_sign={same} opposite_sign={len(transcript)-same}':
        raise ValueError('incomplete Lean replay')
    for idx,err in ((0,'signed view'),(-1,'rank, frozen price')):
        damaged=transcript[0].split()
        damaged[idx]=str(int(damaged[idx])+1)
        bad=subprocess.run(cmd,cwd=lean,env=env,input=' '.join(damaged)+'\n',text=True,capture_output=True)
        if bad.returncode==0 or err not in bad.stderr: raise ValueError('altered signed replay accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'strata.csv',[dict(sequence=s,qp=q,component='YUV'[c],axis='left' if left else 'up',
        cutoff=cut,same_sign=same,**cell) for (s,q,c,left,cut,same),cell in sorted(cells.items())])
    def result(s,cell,**fields):
        return dict(sequence=s,**fields,**cell,gate_minus_17_estimated_bits=cell['gate_minus_17_q15']/32768,
            always_minus_17_estimated_bits=cell['always_minus_17_q15']/32768)
    write_csv(args.out/'per_point.csv',[result(s,byseq[s,q],qp=q) for s,q in sorted(seen)])
    sums = []
    for s in names:
        cell=Counter()
        for q in QPS: cell.update(byseq[s,q])
        sums.append(result(s,cell))
    write_csv(args.out/'per_sequence.csv',sums)
    (args.out/'identity.json').write_text(json.dumps(dict(scope='solitary direct magnitude, actual frozen CF2/CF10',
        checked=checked,proofs=proofs.splitlines(),source_commit='f052506',decoder_sha256=sha(decoder),
        transcript_sha256=sha(source),rejected_corruption=['early sign','selected native price'],captures=captures),indent=2)+'\n')


if __name__=='__main__':
    main()
