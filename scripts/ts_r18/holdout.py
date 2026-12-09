"""Run one bounded independent Current point, then observe the three luma trials."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from build import RAW, ROOT, digest
from j_capture import ALL_CASES, CASES, HOLDOUT, capture, paths, reference
from native import replay
from selected_results import decoder
from window_batch import run_point


def eligible(panel):
    issued = json.loads((panel/'final_writer/identity.json').read_text())
    if not issued['complete_ownership'] or issued['pictures']!=256 or issued['equivalent_pilot_points']!=2:
        raise ValueError('incomplete final Writer linkage')
    # The two controls and the proposed intervention share each Current entrance.
    for report,name in [('windows.csv','best_delta_bits_sum'),('final_writer/points.csv','effective_bits')]:
        with (panel/report).open() as stream:
            rows=[r for r in csv.DictReader(stream) if r.get('slice_type','all')=='all']
        for seq in ('BasketballPass','BQSquare'):
            sums={}
            for mode in ('r18_children','r18_local'):
                block=[r for r in rows if r['sequence']==seq and r['method']==mode]
                if len(block)!=4 or {(r['start'],r['qp']) for r in block}!={(str(t),str(q)) for t in (96,352) for q in (27,32)}:
                    raise ValueError('incomplete development point set')
                sums[mode]=sum(Decimal(r[name]) for r in block)
            if sums['r18_children']>=min(Decimal(0),sums['r18_local']):
                return False
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',type=int,choices=range(len(CASES),len(ALL_CASES)),required=True)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    spec=json.loads(HOLDOUT.read_text())
    case=ALL_CASES[args.case]
    seq,skip,q=case
    anchor=ROOT/spec['raw']
    if not args.dry_run and not eligible(HOLDOUT.parent/'selected8'):
        raise ValueError('development criterion not met')
    probe=RAW/'selected'/spec['probe']/'EncoderApp'
    reader=ROOT/'runs/ts_amp_r17/prefix_observer/DecoderApp'
    if digest(probe)!=spec['probe'] or digest(reader)!=spec['reader']:
        raise ValueError('unregistered diagnostic binary')
    point=argparse.Namespace(start=skip,mode='current',sequence=seq,qp=q,
                             output=anchor/'plans' if args.dry_run else anchor,dry_run=args.dry_run)
    run_point(point,spec)
    if args.dry_run:
        return
    row,_=reference(case)
    selected=RAW/'j_holdout'
    dest=paths(selected,case)
    dest.mkdir(exist_ok=True,parents=True)
    # Retain only the selected-TU digest and measured RD tuple after verifying
    # every picture of the fresh native readback.
    with TemporaryDirectory(dir=anchor) as tmp:
        log=Path(tmp)/'reader.log'
        replay(row,reader,log,anchor)
        result=dict(case=args.case,reader=spec['reader'],stream=row['stream_sha'],
                    anchor_receipt=row['resume_fingerprint'],pictures=decoder(log),
                    point={k:row[k] for k in ('sequence','start','qp','frames','rate_kbps','psnr_y_db',
                                               'psnr_u_db','psnr_v_db','enc_cpu_s','dec_cpu_s','stream_sha')})
        info=json.dumps(result,indent=2)+'\n'
        out=dest/'selected_decoder.json'
        if out.exists():
            if out.read_text()!=info:
                raise ValueError('conflicting readback')
        else:
            ready=Path(tmp)/'selected_decoder.json'
            ready.write_text(info)
            ready.rename(out)
    capture(selected,probe,case)


if __name__=='__main__':
    main()
