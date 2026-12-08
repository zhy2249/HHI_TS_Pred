"""Inspect registered native jobs or copy their interrupted files into a new recovery snapshot."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from results import EXTRA_RUNTIME, PANELS, QPS, ROOT, directory_name


def state(stem, frames):
    marker=stem.with_suffix('.done.json')
    if marker.is_file():
        try:
            spec=json.loads(marker.read_text())
            row=spec['result']
            if (row['status']=='ok' and row['decode_status']=='ok' and row['encoded_frames']==frames
                    and stem.with_suffix('.bin').stat().st_size==spec['bitstream_bytes']):
                return 'marker_ok'
        except (OSError, ValueError, KeyError):
            pass
        return 'invalid_marker'
    return 'partial' if any(stem.with_suffix(ext).is_file() for ext in ('.encode.log','.bin','.decode.log')) else 'pending'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--panels',nargs='+',choices=PANELS,default=[
        'bubbles250','pps12_bubbles250','independent_pps9','independent_sparse9','dev_pps_r8_3','pps_r8_race150','pair_exact3','pair_exact_race150'])
    parser.add_argument('--pps12-ce',action='store_true',help='include both complete-length high-QP C/E subsets')
    parser.add_argument('--snapshot',type=Path,help='copy existing partial files to a fresh directory after writers have stopped')
    args=parser.parse_args()
    partial=set()
    tasks=[]
    for name in args.panels:
        frames,sequences,methods=PANELS[name]
        tasks.extend((name,mode,folder,sequences,frames,QPS) for mode,folder,_ in methods)
    if args.pps12_ce or 'pps12_bubbles250' in args.panels:
        for seq,short,n in (('RaceHorsesC','racec',150),('Johnny','johnny',300)):
            tasks.extend([('pps12_ce_high','r16_median_pps32',f'pps12_full/{short}_high',(seq,),n,(32,37)),
                          ('pps12_ce_high','current',f'pps12_full/{short}_control',(seq,),n,(37,))])
    for name,mode,folder,sequences,frames,qps in tasks:
        counts=Counter()
        progress=[]
        for sequence in sequences:
            directory=args.runs/folder/directory_name(EXTRA_RUNTIME.get(mode,mode))/('LBeu_'+sequence)
            for qp in qps:
                stem=directory/f'LBeu_{sequence}_QP{qp}'
                status=state(stem,frames)
                counts[status]+=1
                if status in ('partial','invalid_marker'):
                    log=stem.with_suffix('.encode.log')
                    pocs=sum(line.startswith(b'POC') for line in log.read_bytes().splitlines()) if log.is_file() else 0
                    progress.append(f'{sequence}/Q{qp}={pocs}/{frames}')
                    partial.add(stem)
        print(name,mode,','.join(sequences),dict(counts),' '.join(progress))
    if not args.snapshot:
        return
    dest=args.snapshot.resolve()
    if dest.exists() or not partial:
        raise ValueError('require interrupted jobs and a new snapshot directory')
    dest.parent.mkdir(parents=True,exist_ok=True)
    # The canonical run directory stays intact. Publish the copy only after a
    # second read confirms that the source files and job states stayed stable.
    with TemporaryDirectory(dir=dest.parent) as tmp:
        copy=Path(tmp)/'snapshot'
        copy.mkdir()
        manifest=[]
        for stem in sorted(partial):
            for ext in ('.encode.log','.bin','.decode.log','.done.json'):
                path=stem.with_suffix(ext)
                if not path.is_file(): continue
                data=path.read_bytes()
                rel=path.relative_to(args.runs)
                target=copy/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data)
                manifest.append(dict(path=str(rel),size=len(data),sha256=hashlib.sha256(data).hexdigest(),
                    logged_pocs=sum(line.startswith(b'POC') for line in data.splitlines()) if ext=='.encode.log' else None))
        if any(hashlib.sha256((args.runs/r['path']).read_bytes()).hexdigest()!=r['sha256'] for r in manifest):
            raise RuntimeError('source changed during snapshot, wait for the active job')
        expected={str(stem.with_suffix(ext).relative_to(args.runs)) for stem in partial
                  for ext in ('.encode.log','.bin','.decode.log','.done.json') if stem.with_suffix(ext).is_file()}
        if expected!={r['path'] for r in manifest}:
            raise RuntimeError('job state changed during snapshot')
        (copy/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        copy.rename(dest)
    print('saved',dest,'jobs',len(partial),'files',len(manifest))


if __name__=='__main__':
    main()
