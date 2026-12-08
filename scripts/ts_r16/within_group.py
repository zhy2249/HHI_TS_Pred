"""Price a causal parent choice at coefficient granularity on frozen native CGs."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from results import ROOT, sha, write_csv


def measure(entries):
    """Both ranks use the recovered absolute level; only the charge uses the actual cutoff."""
    state = seen = False
    paid = lower = original = best = choices = different = changes = 0
    for i, (rank17, rank11, cost17, cost11) in enumerate(entries):
        if rank17 == rank11 and cost17 != cost11:
            raise ValueError('same native rank with unequal price')
        choices += int(state) << i
        original += cost17
        paid += cost11 if state else cost17
        lower += min(cost17, cost11) if seen else cost17
        best += min(cost17, cost11)
        if rank17 != rank11:
            different += 1
            changes += state
            state = rank11 < rank17
            seen = True
    if not best <= lower <= min(original, paid):
        raise ValueError('rank information bound')
    stats = Counter(groups=1, regular_nonzeros=len(entries), different_ranks=different,
                    groups_with_disagreement=int(seen), groups_with_multiple=int(different > 1),
                    later_different_ranks=max(0,different-1), switched_different_ranks=changes,
                    rank_minus_17_q15=paid-original, bound_minus_17_q15=lower-original,
                    oracle_minus_17_q15=best-original)
    row = [paid, lower, choices, len(entries), *(v for item in entries for v in item)]
    return stats, ' '.join(map(str, row))


def capture_groups(path):
    entries = None
    for line in path.read_text().splitlines():
        if line.startswith('@R16CGPARENT '):
            if entries is not None:
                yield entries
            entries = []
        elif line.startswith('@R8PARENT '):
            fields = list(map(int, line.split()[1:]))
            if entries is None or len(fields) != 13 or fields[1] not in (2,10):
                raise ValueError(f'unexpected native record {path}')
            entries.append(fields[-4:])
    if entries is None:
        raise ValueError(f'missing logged CG boundary {path}')
    yield entries


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--raw', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    source = json.loads(args.source.read_text())
    if args.out.exists() or sha(args.raw/'replay.txt') != source['transcript_sha256']:
        raise ValueError('use the verified native group capture and a new output')
    per_point, transcript = [], []
    totals = defaultdict(Counter)
    for stream in source['captures']:
        sequence, qp = stream['sequence'], stream['qp']
        path = args.raw/f'LBeu_{sequence}_QP{qp}.log'
        if sha(path) != stream['log_sha256']:
            raise ValueError(f'changed native group log {path}')
        counts = Counter()
        for entries in capture_groups(path):
            stats, row = measure(entries)
            counts.update(stats)
            transcript.append(row)
        if (counts['regular_nonzeros'], counts['different_ranks']) != (stream['regular_nonzeros'],stream['different_ranks']):
            raise ValueError('source no longer matches the real parent replay')
        per_point.append(dict(sequence=sequence, qp=qp, **counts))
        totals[sequence].update(counts)
    lean = ROOT/'lean'
    env = {**os.environ, 'PATH':str(Path.home()/'.elan/bin')+os.pathsep+os.environ['PATH']}
    module = 'TSPred.WithinGroup'
    subprocess.run(['lake','build',module], cwd=lean, env=env, check=True)
    subprocess.run(['lake','env','leanchecker',module], cwd=lean, env=env, check=True)
    with TemporaryDirectory() as temp:
        audit = Path(temp)/'Audit.lean'
        names = ['bound','rank_bound','causal','equal_prices','chosen_inverse']
        audit.write_text('import '+module+'\n'+''.join('#print axioms TSPred.R8Minimax.WithinGroup.'+n+'\n' for n in names))
        proofs = subprocess.check_output(['lake','env','lean',audit],cwd=lean,env=env,text=True)
        used = {s.strip() for g in re.findall(r'depends on axioms: \[(.*?)\]',proofs) for s in g.split(',')}
        if not used <= {'propext','Quot.sound','Classical.choice'} or any('.'+name not in proofs for name in names):
            raise ValueError('unverified proof dependency')
    cmd = ['lake','env','lean','--run','CheckWithinGroup.lean']
    checked = subprocess.check_output(cmd,cwd=lean,env=env,input='\n'.join(transcript)+'\n',text=True).strip()
    expected = 'PASS groups={} regular_nonzeros={}'.format(len(transcript),sum(r['regular_nonzeros'] for r in per_point))
    if checked != expected:
        raise ValueError(checked)
    wrong = next(s.split() for s in transcript if int(s.split()[3]) > 0)
    wrong[2] = str(int(wrong[2]) ^ 1)
    bad = subprocess.run(cmd,cwd=lean,env=env,input=' '.join(wrong)+'\n',capture_output=True,text=True)
    if bad.returncode == 0 or 'within-CG choice' not in bad.stderr:
        raise ValueError('altered first choice accepted')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',per_point)
    write_csv(args.out/'per_sequence.csv',[
        dict(sequence=s,**counts,**{k.replace('_q15','_estimated_bits'):v/32768 for k,v in counts.items() if k.endswith('_q15')})
        for s,counts in sorted(totals.items())])
    (args.out/'identity.json').write_text(json.dumps(dict(scope='fixed q and native cutoff, state reset per CG',
        source_sha256=sha(args.source),checked=checked,proofs=proofs.splitlines(),altered_first_choice='rejected'),indent=2)+'\n')


if __name__ == '__main__':
    main()
