"""Locate reconstruction and RD differences in the original full-length low-delay streams."""
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
import re

from results import ROOT, WHOLE_PANELS, sha, write_csv
from check_bugfix_anchor import FRAME, MD5, RD
from windows import undouble

@dataclass
class Picture:
    poc: int
    slice_type: str
    tid: int
    qp: int
    bits: int
    psnr: tuple
    hashes: tuple

def parse(row,runs,fps=None):
    stem=runs/row['result']
    enc=stem.with_suffix('.encode.log')
    if row['status']!='measured' or sha(enc)!=row['encode_log_sha']: raise ValueError('changed original source')
    frames=[]
    for line in enc.read_text().splitlines():
        if not line.startswith('POC'): continue
        f,rd,h=FRAME.search(line),RD.search(line),MD5.search(line)
        q=re.search(r'\bQP\s+(-?\d+)\s*\)',line)
        tid=re.search(r'\bTId:\s*(\d+)',line)
        if not all((f,rd,h,q,tid)) or int(f[1])!=len(frames): raise ValueError('nonchronological native log')
        frames.append(Picture(int(f[1]),f[2],int(tid[1]),int(q[1]),int(rd[1]),
            tuple(undouble(rd[i]) for i in (2,3,4)),tuple(h[1].split(','))))
    n=int(row['frames'])
    if len(frames)!=n or n!=int(row['md5_pocs']): raise ValueError('missing original MD5')
    if fps is None:
        fps={'RaceHorses':30,'BlowingBubbles':50}[row['sequence']]
    endpoint=[round(sum(p.bits for p in frames)*fps/(1000*n),4),
              *[round(sum(p.psnr[c] for p in frames)/n,4) for c in range(3)]]
    if endpoint!=[float(row[k]) for k in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')]:
        raise ValueError('picture aggregation does not reproduce rated point')
    return frames

def aggregate(pairs):
    a,b=zip(*pairs)
    n=len(pairs)
    same=[x.hashes==y.hashes for x,y in pairs]
    changed=[x.poc for x,y in pairs if x.hashes!=y.hashes]
    return dict(pictures=n,first_changed_poc=min(changed) if changed else '',last_changed_poc=max(changed) if changed else '',
        same_reconstruction_pocs=sum(same),same_bits=sum(x.bits==y.bits for x,y in pairs),
        same_slice_qp=sum(x.qp==y.qp for x,y in pairs),
        anchor_bits=sum(x.bits for x in a),test_bits=sum(x.bits for x in b),
        delta_bits=sum(y.bits-x.bits for x,y in pairs),
        **{f'same_{c}_recon_pocs':sum(x.hashes[i]==y.hashes[i] for x,y in pairs) for i,c in enumerate('yuv')},
        **{f'mean_delta_psnr_{c}_db':sum(y.psnr[i]-x.psnr[i] for x,y in pairs)/n for i,c in enumerate('yuv')})

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    with (args.panel/'rd_points.csv').open() as f: rows=list(csv.DictReader(f))
    with (args.panel/'sequence_bdrate.csv').open() as f: curves=list(csv.DictReader(f))
    phase=rows[0]['phase']
    if phase not in WHOLE_PANELS or any(r['phase']!=phase for r in rows): raise ValueError('requires a complete full length')
    grid={(r['mode'],r['sequence'],int(r['qp'])):parse(r,args.runs) for r in rows}
    full,byposition=[],[]
    for curve in curves:
        base,test,seq=curve['anchor'],curve['test'],curve['sequence']
        if curve['status']!='complete' or int(curve['imputed_points']): raise ValueError('invalid rated curve')
        for q in (22,27,32,37):
            left,right=grid[base,seq,q],grid[test,seq,q]
            pairs=list(zip(left,right))
            if any(a.poc!=b.poc or a.slice_type!=b.slice_type or a.tid!=b.tid for a,b in pairs):
                raise ValueError('unmatched picture or temporal structure')
            head=dict(sequence=seq,qp=q,anchor=base,test=test)
            summary=aggregate(pairs)
            full.append(dict(**head,**summary))
            groups={}
            for a,b in pairs:
                # The registered INI uses GOP8 and an initial I picture.
                group='initial_I' if a.poc==0 else 'GOP8_'+str((a.poc-1)%8+1)
                groups.setdefault(group,[]).append((a,b))
            fragments=[]
            for group,ps in groups.items():
                data=aggregate(ps)
                fragments.append(data)
                byposition.append(dict(**head,position=group,**data))
            if any(sum(x[k] for x in fragments)!=summary[k] for k in ('pictures','anchor_bits','test_bits','same_reconstruction_pocs')):
                raise ValueError('GOP decomposition')
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',full)
    write_csv(args.out/'by_gop_position.csv',byposition)

if __name__=='__main__':
    main()
