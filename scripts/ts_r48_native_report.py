#!/usr/bin/env python3
"""Verify native encoder outputs against independent fixed-q arithmetic and the official reference."""
import argparse
import csv
import json
import re
from pathlib import Path

from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def time_used(log):
    text=log.read_text();match=re.search(r'Total Time:\s*([0-9.]+) sec\. \[user\]\s*([0-9.]+) sec\. \[elapsed\]',text)
    if not match:raise ValueError('missing native encoder time')
    return tuple(map(float,match.groups()))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r48/native')
    p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r48/wire');p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);points=[];pictures=[];ids=[]
    for receipt in sorted(a.work.glob('*/*/ok.json')):
        v=json.loads(receipt.read_text());s=v['signature'];n=s['case'];d=receipt.parent/v['attempt']
        if any(sha(d/k)!=h for k,h in v['outputs'].items()):raise ValueError('native receipt differs')
        _,ref=read_arm(folder(n),'reference');frames=s['frames'];mask=s['mask']
        wire=a.wire/n/f'wire_m{4*mask}.bin'
        if frames==32 and sha(wire)!=sha(d/'stream.bin'):raise ValueError('native encode differs from independent arithmetic')
        tu,tw=time_used(d/'encode.log');au,aw=time_used(ref/'encode.log')
        for row in csv.DictReader((d/'pictures.csv').open()):pictures.append(dict(name=n,frames=frames,mask=mask,**row))
        points.append(dict(name=n,frames=frames,mask=mask,independently_identical_bytes=frames==32,same_md5=v['same_anchor_md5'],
            same_hex_component_quality=v['same_anchor_quality'],native_delta_picture_bits=v['delta_picture_bits'],
            encoder_user=tu,encoder_elapsed=tw,original_reference_user=au if frames==32 else '',original_reference_elapsed=aw if frames==32 else '',
            active_file_bits=v['file_bits'],reference_sha=sha(ref/'stream.bin'),stream_sha=sha(d/'stream.bin')))
        ids.append(dict(name=n,frames=frames,mask=mask,receipt=sha(receipt),sources=s['binaries'],cpu=v['cpu'],attempt=v['attempt']))
    write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
