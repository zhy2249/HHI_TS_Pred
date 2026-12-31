"""Audit extracted E8.3 tables, model hashes and optional local bitstreams without video files."""
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path
from rd import BD, count, sequence_result, self_test

base = Path(__file__).resolve().parents[2]
folder = base / 'docs/experiments/results/atg_e83_20261216'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rows(name):
    with (folder / (name + '.csv')).open(newline='') as fp:
        return list(csv.DictReader(fp))

def equal(x, y):
    assert abs(float(x) - float(y)) < 1e-8, (x, y)

def curves(stage):
    points = rows(stage + '_points')
    data = {(v['title'], v['method'], int(v['qp'])): v for v in points}
    assert len(points) == len(data) == 40
    ref = rows(stage + '_curves')
    totals = rows(stage + '_means')
    assert len(ref) == 20 and len(totals) == 10
    checks = ref + (rows('native_qp') if stage == 'native' else [])
    for c in checks:
        a = []
        for q in (22, 27, 32, 37):
            x = dict(qp=q, anchor_record_status='pass', status='measured')
            test = c['method'] if int(c.get('replaced', q)) == q else c['reference']
            for side, model in [('anchor', c['reference']), ('test', test)]:
                item = data[c['title'], model, q]
                for k in ('rate_kbps', 'psnr_y_db', 'psnr_u_db', 'psnr_v_db'):
                    x[side+'_'+k] = float(item[k])
            a.append(x)
        result = sequence_result(a)
        assert result['status'] == 'complete' and float(c['vba_gap']) < 1e-8
        for k in BD:
            equal(result[k], c[k])
    for c in totals:
        pair = [v for v in ref if (v['method'], v['reference']) == (c['method'], c['reference'])]
        assert len(pair) == 2
        for k in BD:
            equal(statistics.mean(float(v[k]) for v in pair), c[k])
    print(stage, len(points), 'points and', len(checks), 'curves OK')
    return data

def clocks(group):
    raw = rows(group + '/time')
    stats = rows(group + '/summary')
    data = {(v['case'], v['method'], int(v['cycle'])): float(v['cpu_s']) for v in raw}
    names = {v['case'] for v in raw}
    n = int(stats[0]['cycles'])
    assert len(data) == len(raw) == n * len(names) * len(stats)
    dt = {x['method']: sum(statistics.median(data[c, x['method'], j] for j in range(n))
                           for c in names) for x in stats}
    for x in stats:
        equal(dt[x['method']], x['median_sum_s'])
        equal(100 * dt[x['method']] / dt['Current'], x['pct_current'])
    print(group, len(data), 'measurements OK')

def inputs(p, catalog, points):
    assert sha(p / 'cases.json') == catalog['inputs']
    emitted = {v['sha256']: v for v in points}
    manifest = json.loads((p / 'cases.json').read_text())
    assert len(manifest) == 12
    for c in manifest:
        for m in catalog['methods']:
            z = p / c['case'] / f'v{m}.bin'
            digest = sha(z)
            assert digest == c[m]
            entry = emitted[digest]
            assert entry['profile'] == m and int(entry['bits']) == count(z.read_bytes())
            assert int(entry['file_bits']) == z.stat().st_size * 8
    print('60 local streams, SHA256 and HHI bit counts OK')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Do not run with -O')
    self_test()
    cat = json.loads((folder / 'catalog.json').read_text())
    if (base / 'E83-SHA256SUMS').exists():
        assert sha(base / 'E83-SHA256SUMS') == cat['source']
    for f, digest in cat['static_models'].items():
        assert sha(base / 'source/Lib/CommonLib' / f) == digest
    for tag, digest in cat['cfg'].items():
        assert sha(base / 'cfg' / f'encoder_{tag}_nx2High.cfg') == digest
    main = curves('native')
    replay = curves('replay')
    history = curves('history')
    for k, entry in main.items():
        assert entry['sha256'] == replay[k]['sha256']
        assert entry['rec'] == entry['decoder_rec'] == main[k[0], 'Current', k[2]]['rec']
        assert entry['md5_count'] == '3'
    for group in ('time_main', 'time_history', 'time_edge'):
        clocks(group)
    stat = rows('analyser')
    assert len(stat) == 60 and sum(int(v['pictures']) for v in stat) == 760
    assert len({(v['case'], v['yuv_sha']) for v in stat}) == 12
    if len(sys.argv) > 1:
        inputs(Path(sys.argv[1]), cat, [*main.values(), *history.values()])
    print('E8.3 checks passed')
