#!/usr/bin/env python3
"""Replay registered R82 streams on ordinary decoders in paired order and check all picture hashes."""
import argparse
import itertools
import json
import os
from pathlib import Path
import resource
import statistics
import subprocess
import tempfile
import time

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_results import write_csv
from ts_r20_window import sha


def cpu():
    stats = resource.getrusage(resource.RUSAGE_CHILDREN)
    return stats.ru_utime + stats.ru_stime


def registered_stream(root, record):
    name = record['name']
    directory = root / 'runs/ts_r82/wire' / name
    receipt = directory / 'wire.json'
    if sha(receipt) != record['wire'] or sha(directory / 'received.json') != record['independent_receiver']:
        raise ValueError(f'different signed decoder input for {name}')
    meta = json.loads(receipt.read_text())
    if name.startswith('full_'):
        case = root / 'runs/ts_r76' / name
    else:
        locations = ('ts_rd_reference', 'ts_rd_span', 'ts_r20/windows')
        case = next(root / 'runs' / d / name / 'reference' for d in locations
                    if (root / 'runs' / d / name / 'reference/ok.json').is_file())
    if sha(case / 'ok.json') != meta['inputs']['input']:
        raise ValueError(f'different native source for {name}')
    baseline = json.loads((case / 'ok.json').read_text())
    src = case / baseline['attempt']
    stream = directory / meta['active_stream']
    hashes = baseline.get('outputs') or baseline['files']
    if (sha(stream) != meta['files'][meta['active_stream']] or sha(src / 'stream.bin') != meta['inputs']['original']
            or sha(src / 'encode.log') != hashes['encode.log']):
        raise ValueError(f'changed payload or quality log for {name}')
    expected, _ = check_log(src / 'encode.log', meta['frames'], False, False)
    return {'r82': stream, 'current': src / 'stream.bin'}, expected


def compare(name, expected, arms, work, orders):
    results = []
    env = {k: v for k, v in os.environ.items() if not k.startswith(('TS_', 'HHI_R', 'DMTCP_', 'LD_PRELOAD'))}
    for block, order in enumerate(orders):
        dest = work / name / str(block)
        dest.mkdir(parents=True, exist_ok=True)
        done = dest / 'checked.json'
        if not done.is_file():
            attempt = Path(tempfile.mkdtemp(prefix='trial_', dir=dest))
            trial = []
            for pos, label in enumerate(order):
                exe, stream, mode, compiled = arms[label]
                log = attempt / (label + '.log')
                with log.open('xb') as fp:
                    start, t = time.monotonic(), cpu()
                    subprocess.run([str(exe), '-b', str(stream)], stdout=fp, stderr=subprocess.STDOUT,
                                   env=env, cwd=attempt, check=True, timeout=240)
                    used, elapsed = cpu() - t, time.monotonic() - start
                if check_log(log, len(expected), True, True)[0] != expected:
                    raise ValueError(f'picture mismatch in {name} / {label}')
                banner = f'compiled={int(compiled)} enabled={int(mode == "r82")} mask={7 if mode == "r82" else 0}'
                if 'TS R82 decoder ' + banner not in log.read_text():
                    raise ValueError(f'unexpected decoder mode in {name} / {label}')
                trial.append(dict(name=name, frames=len(expected), block=block, position=pos,
                                  arm=label, cpu=used, wall=elapsed, log=sha(log)))
            sync_files(attempt / (r['arm'] + '.log') for r in trial)
            publish_text(done, json.dumps(dict(boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                                               attempt=attempt.name, rows=trial), indent=2) + '\n')
        completed = json.loads(done.read_text())
        if [r['arm'] for r in completed['rows']] != list(order):
            raise ValueError('wrong crossover order')
        for row in completed['rows']:
            log = dest / completed['attempt'] / (row['arm'] + '.log')
            if sha(log) != row['log']:
                raise ValueError(f'timing log changed: {log}')
            if block or len(orders) == 1:
                results.append(dict(**row, boot=completed['boot']))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names', nargs='*', help='registered windows, default all')
    parser.add_argument('--data', type=Path, required=True, help='worktree with registered Current and R82 streams')
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--syntax', choices=('r82', 'current', 'overhead', 'inactive', 'signalled'), default='r82',
                        help='compare fixed streams, both active tools, the compiled-out/idle tool, or the SPS effect in one binary')
    parser.add_argument('--cycles', type=int, choices=range(0, 9), default=1,
                        help='each cycle is AB then BA; 0 checks both decoders once without timing conclusions')
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    affinity = sorted(os.sched_getaffinity(0))
    if args.cycles and len(affinity) != 1:
        parser.error('pin paired measurements to one logical core')
    data = args.data.resolve()
    source = data / 'docs/experiments/results/r82_target/normal_receiver/identity.json'
    records = {r['name']: r for r in json.loads(source.read_text())['points']}
    names = args.names or list(records)
    if set(names) - records.keys() or len(names) != len(set(names)):
        parser.error('unknown or duplicate registered case')
    work, out = args.work.resolve(), args.out.resolve()
    for d in (work, out):
        d.mkdir(parents=True, exist_ok=True)
    apps = {'before': args.before.resolve(), 'after': args.after.resolve()}
    if args.syntax == 'signalled' and sha(args.before) != sha(args.after):
        parser.error('the SPS effect requires one identical binary')
    orders = [tuple(apps), *list(itertools.permutations(apps)) * args.cycles]
    plan = dict(syntax=args.syntax, programs={k: sha(p) for k, p in apps.items()}, registration=sha(source),
                windows=names, orders=orders, exclude_warmup=bool(args.cycles), affinity=affinity)
    publish_text(work / 'plan.json', json.dumps(plan, indent=2) + '\n')
    results, summary, checked = [], [], []
    for name in names:
        streams, expected = registered_stream(data, records[name])
        modes = dict(before='r82' if args.syntax == 'r82' else 'current',
                     after='current' if args.syntax in ('current', 'inactive') else 'r82')
        enabled = dict(before=args.syntax in ('r82', 'signalled'), after=args.syntax != 'current')
        arms = {k: (exe, streams[modes[k]], modes[k], enabled[k]) for k, exe in apps.items()}
        trial = compare(name, expected, arms, work, orders)
        checked.append(dict(name=name, frames=len(expected), before_stream=sha(streams[modes['before']]),
                            after_stream=sha(streams[modes['after']])))
        results.extend(trial)
        if args.cycles:
            t = {k: [v['cpu'] for v in trial if v['arm'] == k] for k in apps}
            ratios = [b / a for a, b in zip(t['before'], t['after'])]
            summary.append(dict(name=name, frames=len(expected), pairs=len(ratios), before_cpu=sum(t['before']),
                                after_cpu=sum(t['after']), cpu_ratio=100 * sum(t['after']) / sum(t['before']),
                                median_ratio=100 * statistics.median(ratios), faster=sum(x < 1 for x in ratios)))
    write_csv(out / 'windows.csv', checked)
    report = dict(plan=plan, verified_pictures_per_decoder=sum(r['frames'] for r in checked))
    if summary:
        write_csv(out / 'times.csv', results)
        write_csv(out / 'ratios.csv', summary)
        report.update(cpu_sum_ratio=100 * sum(r['after_cpu'] for r in summary) / sum(r['before_cpu'] for r in summary),
                      mean_window_ratio=statistics.mean(r['cpu_ratio'] for r in summary))
    publish_text(out / 'identity.json', json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'plan'}))


if __name__ == '__main__':
    main()
