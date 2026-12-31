#!/usr/bin/env python3
"""Verify that zero has neutral static scores for every M1 table address.
No codec or source editing. Run after building CabacModelTraining.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def arrays(path):
    ret = {}
    for name, cols, block in re.findall(
            r'(vrm|w1|joint4|joint8)\[\d+\]\[(\d+)\] = \{\n(.*?)\n\};', path.read_text(), re.S):
        result = []
        for row in block.splitlines():
            vals = [int(v) for v in re.findall(r'-?\d+', row)]
            require(len(vals) == int(cols), name)
            if int(cols) == 32:
                vals = [v & 15 for v in vals] + [v >> 4 for v in vals]
            result.append(vals)
        ret[name] = result
    require({k: len(v) for k, v in ret.items()} == dict(vrm=151, w1=286, joint4=292, joint8=62), "layout")
    return ret


def paths(source, method):
    code = source.split('State::' + method + '(')[1]
    body = code.split('} // namespace e10')[0].split('unsigned State::')[0].split('default:')[0]
    for group, part in re.findall(r'case (\d+):(.+?)(?=case |\Z)', body, re.S):
        score = 0
        terms = []
        for line in part.splitlines():
            init = re.search(r'(?:int d0?\s*=\s*|d0 \+= )(-?\d+)', line)
            if init:
                score += int(init[1])
            table = re.search(r'(part|weight)<(\d+)>\((\d+),', line)
            if table:
                scale, idx = int(table[2]), int(table[3])
                terms.append(('w1', idx, 1 << scale) if table[1] == 'part' else ('joint4', idx, scale))
            direct = re.search(r'(weights|fullScore)\[(\d+)\]\[', line)
            if direct:
                terms.append(('vrm' if direct[1] == 'weights' else 'joint8', int(direct[2]), 1))
            if 'return finish(' in line or 'return project<' in line:
                yield group, score, terms.copy()
        if method == 'temporal':
            yield group, score, terms


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, required=True)
    args = parser.parse_args()
    trainer = args.bin.resolve() / 'CabacModelTraining'
    common = Path(__file__).resolve().parents[2] / 'Lib' / 'CommonLib'
    original = arrays(common / 'E10ModelWeights.inl')
    source = (common / 'E10Models.inl').read_text()
    with tempfile.TemporaryDirectory(prefix='cold-cabac-') as td:
        for g, methods, expected in [(1, ['temporal'], 16), (2, ['limited', 'request'], 39), (3, ['additive'], 25)]:
            out = Path(td) / f'zero{g}.inl'
            subprocess.run([trainer, 'zero', '--group', str(g), '--out', out], check=True, stdout=subprocess.PIPE)
            params = arrays(out)
            used = set()
            n = 0
            for method in methods:
                for family, bias, hits in paths(source, method):
                    total = bias
                    for name, idx, scale in hits:
                        cells = params[name][idx]
                        require(len(set(cells)) == 1, (name, idx))
                        total += scale * cells[0]
                        used.add((name, idx))
                    require(hits and total == 0, (g, family, total))
                    n += 1
            selected = {1: ['vrm'], 2: ['w1'], 3: ['joint4', 'joint8']}[g]
            require(n == expected and used == {(a, j) for a in selected for j in range(len(params[a]))}, (g, n))
            require(all(params[a] == original[a] for a in original if a not in selected), 'another group changed')
            print(f'PASS group={g} paths={n} tables={len(used)} static_score=0')


if __name__ == '__main__':
    main()
