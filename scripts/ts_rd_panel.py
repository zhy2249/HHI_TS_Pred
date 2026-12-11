#!/usr/bin/env python3
"""Run one reusable fixed-duration reference window from the retrained LBeu panel."""
import argparse
import fcntl
from pathlib import Path
import re

from ts_r20_window import ROOT, SITE, run_arm

# Freeze sequences and offsets before reading any new reference statistics.
PANEL = {
    'PartyScene': ('C', 96), 'Johnny': ('E', 192),
    'BQMall': ('C', 256), 'FourPeople': ('E', 352),
    'BasketballDrill': ('C', 192), 'RaceHorsesC': ('C', 128), 'KristenAndSara': ('E', 256),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('sequence', choices=PANEL)
    p.add_argument('--qp', type=int, required=True, choices=(22,27,32,37))
    p.add_argument('--frames',type=int,choices=(32,64,96),default=32)
    p.add_argument('--interval',type=int,choices=(1,2),default=1,help='fixed first or disjoint second interval')
    p.add_argument('--videos', type=Path, required=True, help='parent of classC and classE')
    p.add_argument('--bin', type=Path, required=True, help='verified, independent retrained reference pair')
    p.add_argument('--out', type=Path, default=ROOT/'runs/ts_rd_reference')
    args = p.parse_args()
    args.role = 'reference'
    cls,start = PANEL[args.sequence]
    configs = [SITE/'cfg/encoder_lowdelay_nx2High.cfg', SITE/'cfg/per-sequence'/f'{args.sequence}.cfg']
    settings = dict(re.findall(r'^\s*(\w+)\s*:\s*([^#\r\n]+)', configs[1].read_text(), re.M))
    if args.interval==2:
        length=int(settings['FramesToBeEncoded'])
        # Use the opposite end of the sequence, independent of costs or content.
        start=16*((length-args.frames)//16) if start<length//2 else 0
    src = (args.videos/('class'+cls)/settings['InputFile'].strip()).resolve()
    width,height = int(settings['SourceWidth']),int(settings['SourceHeight'])
    if int(settings['InputBitDepth']) != 8 or int(settings['InputChromaFormat']) != 420 or start+args.frames>int(settings['FramesToBeEncoded']):
        raise ValueError('unexpected input format or interval')
    enc,dec = [(args.bin/name).resolve() for name in ('EncoderApp','DecoderApp')]
    span='' if args.frames==32 else f'_f{args.frames}'
    case = args.out.resolve()/f'{args.sequence}_s{start}_q{args.qp}{span}'/'reference'
    case.mkdir(parents=True,exist_ok=True)
    with (case/'.running').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run_arm(args,start,src,configs,enc,dec,case,width=width,height=height,timeout=7200*args.frames//32,frame_count=args.frames)


if __name__ == '__main__':
    main()
