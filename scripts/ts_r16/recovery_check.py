"""Compare intact pre-interruption picture records with their independently restarted encodes."""
import argparse
import json
from pathlib import Path

from results import ROOT, sha, write_csv
from check_bugfix_anchor import FRAME, MD5, RD


def records(path, allow_cut_tail):
    result = []
    cut = False
    for line in path.read_bytes().decode(errors='replace').splitlines():
        if not line.startswith('POC'):
            continue
        picture, digest, rd = FRAME.search(line), MD5.search(line), RD.search(line)
        if not (picture and digest and rd):
            if allow_cut_tail and not cut:
                cut = True
                continue
            raise ValueError(f'malformed picture {path}')
        if cut or int(picture[1]) != len(result):
            raise ValueError(f'non-prefix picture order in {path}')
        result.append((picture[2], *rd.groups(), digest[1]))
    return result, cut


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--interrupted', type=Path, required=True)
    parser.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    archive = json.loads((args.interrupted/'manifest.json').read_text())
    rows = []
    for r in archive:
        rel = Path(r['path'])
        old = args.interrupted/rel
        if sha(old) != r['sha256'] or old.stat().st_size != r['size']:
            raise ValueError(f'interrupted input changed {old}')
        if r['logged_pocs'] is None:
            continue
        new = args.runs/rel
        marker = json.loads(new.with_suffix('').with_suffix('.done.json').read_text())['result']
        if marker['status'] != 'ok' or marker['decode_status'] != 'ok':
            raise ValueError(f'recovery did not complete {new}')
        previous, cut = records(old, True)
        final, _ = records(new, False)
        if (len(previous)+int(cut) != r['logged_pocs'] or len(final) != marker['encoded_frames']
                or previous != final[:len(previous)]):
            raise ValueError(f'restarted picture differs from a complete interrupted record {new}')
        rows.append(dict(result=str(rel), preinterruption_log_sha256=r['sha256'],
                         final_log_sha256=sha(new), matched_prefix_pocs=len(previous),
                         ignored_cut_tail=int(cut), final_encoded_pocs=len(final)))
    if args.out.exists() or not rows:
        raise ValueError('expected a new output path and an interrupted log manifest')
    write_csv(args.out,rows)
    print(len(rows),'jobs,',sum(r['matched_prefix_pocs'] for r in rows),'matching intact picture records')


if __name__ == '__main__':
    main()
