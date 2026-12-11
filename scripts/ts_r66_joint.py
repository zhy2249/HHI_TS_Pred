#!/usr/bin/env python3
"""Recode all eight fixed-decision combinations and check single-tool arithmetic against sealed streams."""
import argparse
import csv
import json
import os
import re
import subprocess
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r48_wire import compile_probe
from ts_wire_replay import run_case

POLICIES=(0,4,8,12,16,20,24,28)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--amplitude',type=Path,default=ROOT/'docs/experiments/results/r61_temporal/development')
    p.add_argument('--gate',type=Path,default=ROOT/'docs/experiments/results/r62_zero/development')
    p.add_argument('--version',type=int,choices=(66,69,72),default=66)
    p.add_argument('--decoder',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    tables={}
    for dr,key in ((a.amplitude,'HHI_R61_TABLE'),(a.gate,'HHI_R62_TABLE')):
        model=json.loads((dr/'frozen.json').read_text());file=dr/'table.txt'
        if sha(file)!=model['table']:raise ValueError('changed frozen temporal tool')
        os.environ[key]=str(file.resolve());tables[key]=sha(file)
    profile={66:'joint_temporal',69:'joint_online',72:'joint_reduced'}[a.version]
    if not (w/'DecoderApp').is_file():compile_probe(a.build.resolve(),w,profile)
    rows=[];contrast=[];ids=[]
    for n in a.names:
        new=run_case(w,out,folder(n),a.decoder.resolve() if a.decoder else None,policies=POLICIES,profile=profile);rows+=new
        den=int(new[0]['anchor_picture_bits']);v={int(z['mask']):int(z['file_delta_bits']) for z in new}
        if v[0]!=0:raise ValueError('changed reference')
        single=[]
        for mask,version in ((4,48),(8,61),(16,65)):
            if a.version in (69,72) and version==65:continue
            if a.version==72 and version==48:continue
            base=ROOT/f'runs/ts_r{version}/wire'/n
            if not (base/'wire_m12.bin').exists():continue
            for i in range(int(new[0]['segments'])):
                if sha(base/f'segment_{i:06}_m12.bin')!=sha(w/n/f'segment_{i:06}_m{mask}.bin'):
                    raise ValueError(f'single-tool CABAC mismatch in {n}, R{version}, POC {i}')
            single.append(version)
        pairs=[v[12]-v[4]-v[8],v[20]-v[4]-v[16],v[24]-v[8]-v[16]]
        triple=v[28]-v[12]-v[20]-v[24]+v[4]+v[8]+v[16]
        if v[28]!=v[4]+v[8]+v[16]+sum(pairs)+triple:raise ValueError('wire factorial does not close')
        contrast.append(dict(name=n,frames=new[0]['segments'],anchor_bits=den,sign_bits=v[4],coefficient_bits=v[8],gate_bits=v[16],
            sign_coeff_interaction=pairs[0],sign_gate_interaction=pairs[1],coeff_gate_interaction=pairs[2],three_way=triple,all_bits=v[28],J_pct=100*v[28]/den))
        proof=''
        if a.version in (69,72):
            source=(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h').read_text().split('mantissa={',1)[1].split('};',1)[0]
            mantissa=w/'mantissa.txt';publish(mantissa,'\n'.join(re.findall(r'[0-9]+',source))+'\n')
            wf=w/n/'direct.txt';publish(wf,'\n'.join(s[6:] for s in (w/n/'trace.log').read_text().splitlines() if s.startswith('R68_V '))+'\n')
            proof=subprocess.check_output(['lake','env','lean','--run','CheckProtectedArea.lean',str(mantissa),str(wf)],cwd=ROOT/'lean',text=True).strip()
        if a.version==72:
            ref_gate=ROOT/'runs/ts_r69/wire'/n
            if (ref_gate/'wire_m16.bin').is_file():
                for i in range(int(new[0]['segments'])):
                    if sha(ref_gate/f'segment_{i:06}_m16.bin')!=sha(w/n/f'segment_{i:06}_m16.bin'):raise ValueError('R69 gate arm differs')
                single.append(69)
            wf=w/n/'relative_witnesses.txt';publish(wf,'\n'.join(s[6:] for s in (w/n/'trace.log').read_text().splitlines() if s.startswith('R72_V '))+'\n')
            proof+=' '+subprocess.check_output(['lake','env','lean','--run','CheckReducedSignCost.lean',str(wf)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(name=n,lean=proof,source=new[0]['stream_sha'],probe=sha(w/'DecoderApp'),tables=tables,
            decoder=sha(a.decoder) if a.decoder else None,identical_independent_single_tool_substreams=single))
    write_csv(out/'wire.csv',rows);write_csv(out/'contrast.csv',contrast);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
