#!/usr/bin/env python3
"""Rebuild paired fixed-q J tables from verified R20 window receipts."""
import argparse
import csv
import io
import json
from pathlib import Path
import re
import subprocess

from check_bugfix_anchor import check_log
from ts_r20_window import ROOT, WINDOWS, sha

SCALE = 1 << 15


def read_arm(case, role):
    receipt = json.loads((case/role/'ok.json').read_text())
    path = case/role/receipt['attempt']
    for name, expected in receipt['outputs'].items():
        if sha(path/name) != expected:
            raise ValueError(f'changed {path/name}')
    return receipt, path


def sps_units(stream):
    # NextSoftware2 readNalUnitHeader, including its optional second byte.
    units = []
    for n in re.split(b'\x00\x00(?:\x00)?\x01', stream)[1:]:
        if not n:
            raise ValueError('empty NAL')
        h = n[0]
        nal_type = ((h >> 7) << 4) + (h & 8) + (((n[1] >> 1) & 1) << 2 if h & 1 else 0) + ((h >> 1) & 3)
        if nal_type == 17:
            units.append(n)
    if not units:
        raise ValueError('no SPS in the window')
    return units


def with_flag(nal):
    header_len = 1 + (nal[0] & 1)
    data = nal[header_len:].replace(b'\x00\x00\x03', b'\x00\x00')
    bits = ''.join(f'{x:08b}' for x in data)
    stop = bits.rfind('1')
    if stop < 1 or bits[stop-1] != '0':
        raise ValueError('expected the frozen 10-bit SPS without an extension')
    bits = bits[:stop-1] + '101000000' + bits[stop:]
    rbsp = int(bits,2).to_bytes(len(bits)//8, 'big')
    escaped = bytearray()
    zeros = 0
    for val in rbsp:
        if zeros >= 2 and val < 4:
            escaped.append(3)
            zeros = 0
        escaped.append(val)
        zeros = zeros+1 if val == 0 else 0
    return nal[:header_len] + escaped


def publish(path, content):
    if path.exists():
        if path.read_text() != content:
            raise ValueError(f'use a new result directory for changed data: {path}')
        return
    with path.open('x', newline='') as dst:
        dst.write(content)


def write_csv(path, rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    publish(path, out.getvalue())


def summarize(raw, case, name, qp):
    ref, rp = read_arm(case, 'reference')
    alt, ap = read_arm(case, 'shadow')
    refsig, altsig = ref['signature'], alt['signature']
    for key in ('sequence','frames','start','qp','anchor'):
        if refsig[key] != altsig[key]:
            raise ValueError(f'incompatible {name}: {key}')
    def inputs(sig):
        return {k:v for k,v in sig['identity'].items() if k.endswith(('.cfg','.yuv'))}
    if len(inputs(refsig)) != 3 or inputs(refsig) != inputs(altsig):
        raise ValueError('configuration or material mismatch')
    if ref['outputs']['stream.bin'] != alt['outputs']['stream.bin']:
        raise ValueError('Current-only shadow changed the stream')
    pictures, rd = check_log(rp/'encode.log',32,False,False)
    if (pictures,rd) != check_log(ap/'encode.log',32,False,True):
        raise ValueError('Current shadow differs in pictures, rate or PSNR')
    # First frozen witnesses used one stream. New runs capture numeric stderr separately.
    text = (ap/('encode.stderr' if 'encode.stderr' in alt['outputs'] else 'encode.log')).read_text()
    frac = []
    samples = []
    for line in text.splitlines():
        if line.startswith('R20_J '):
            poc,comp,n,a,b,win,loss = map(int,line.split()[1:])
            if poc not in pictures or comp not in (0,1,2) or n <= 0 or not (0 <= win+loss <= n):
                raise ValueError(line)
            frac.append(dict(poc=poc,component=comp,tus=n,anchor_frac=a,test_frac=b,cheaper=win,dearer=loss))
        elif line.startswith('R20_CHECK '):
            samples.append(line.split(' ',1)[1])
    if not frac or not samples:
        raise ValueError('no J or model evidence')
    trace = raw/f'{case.name}_ranks.txt'
    publish(trace, '\n'.join(samples)+'\n')
    lean = subprocess.check_output(['lake','env','lean','--run','CheckR20.lean',str(trace.resolve())],
                                   cwd=ROOT/'lean',text=True).strip()
    prefix = dict(sequence=name, start=WINDOWS[name][0], qp=qp)
    rows = [dict(**prefix,**row) for row in frac]
    data = (rp/'stream.bin').read_bytes()
    units = sps_units(data)
    virtual = [with_flag(n) for n in units]
    signal = 8*(sum(map(len,virtual))-sum(map(len,units)))
    group = []
    for period in ('all','after_first'):
        first = int(period=='after_first')
        picture_bits = sum(int(bits[0]) for poc,bits in rd.items() if poc>=first)
        for comp in (-1,0,1,2):
            terms = [v for v in frac if v['poc']>=first and (comp < 0 or comp == v['component'])]
            total = {k:sum(v[k] for v in terms) for k in ('tus','anchor_frac','test_frac','cheaper','dearer')}
            change = (total['test_frac']-total['anchor_frac'])/SCALE
            group.append(dict(**prefix,period=period,component=('all' if comp<0 else 'YUV'[comp]),
                              **total, delta_j_over_lambda_bits=change,picture_bits=picture_bits,
                              pct_of_picture_bits=100*change/picture_bits))
    info = dict(**prefix,stream_sha256=ref['outputs']['stream.bin'],file_bits=8*len(data),signal_ebsp_bits=signal,
                sps_count=len(units),reference=ref['signature']['identity'],shadow=alt['signature']['identity'],
                lean=lean,lean_vectors_sha256=sha(trace),raw=str(case),upstream=alt['upstream'])
    if (case/'apply'/'ok.json').exists():
        real, fp = read_arm(case, 'apply')
        payload = (fp/'stream.bin').read_bytes()
        if sps_units(payload) != virtual:
            raise ValueError('applied SPS differs from the predicted experimental flag')
        if payload==data:
            raise ValueError('nontrivial application check')
        # Strip SPS units to ensure that coefficient decisions also changed the stream.
        split = lambda v: re.split(b'\x00\x00(?:\x00)?\x01',v)[1:]
        if [n for n in split(payload) if n not in virtual] == [n for n in split(data) if n not in units]:
            raise ValueError('application changed only the SPS')
        info.update(apply_sha256=real['outputs']['stream.bin'],apply_verified_pictures=real['pictures'],
                    apply_sps_matched=True)
    return rows,group,info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sequences',choices=WINDOWS,nargs='+')
    parser.add_argument('--qp',type=int,default=27)
    parser.add_argument('--raw',type=Path,default=ROOT/'runs/ts_r20/windows')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    combined,totals,identities=[],[],[]
    for name in args.sequences:
        case=args.raw/f'{name}_s{WINDOWS[name][0]}_q{args.qp}'
        rows,group,identity=summarize(args.raw,case,name,args.qp)
        combined.extend(rows)
        totals.extend(group)
        identities.append(identity)
    args.out.mkdir(parents=True,exist_ok=True)
    write_csv(args.out/'pictures.csv',combined)
    write_csv(args.out/'grouped.csv',totals)
    publish(args.out/'identity.json', json.dumps(identities,indent=2,ensure_ascii=False)+'\n')
    for t in totals:
        if t['component']=='all':
            print(t['sequence'],t['period'],t['tus'],t['delta_j_over_lambda_bits'],t['pct_of_picture_bits'])


if __name__ == '__main__':
    main()
