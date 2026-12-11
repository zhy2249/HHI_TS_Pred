#!/usr/bin/env python3
"""Independently decode the paid slice choices and optionally reproduce an entire selected file with EncoderApp."""
import argparse
import csv
import json
import os
import resource
import subprocess
import tempfile
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_durable_result import sync_files,sync_directory
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def environment():
    return {k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--seal',type=Path,required=True);p.add_argument('--streams',type=Path,default=ROOT/'runs/ts_r79/paid')
    p.add_argument('--source',type=Path,default=ROOT/'docs/experiments/results/r79_selector/paid_lengths');p.add_argument('--normal-encode',nargs='*',default=[])
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    data=json.loads((a.source/'identity.json').read_text());pairs={r['name']:[] for r in data}
    for r in csv.DictReader((a.source/'pictures.csv').open()):pairs[r['name']].append(int(r['choice']))
    seal=json.loads((a.seal/'ok.json').read_text());enc=(a.seal/'programs/EncoderApp').resolve();dec=(a.seal/'programs/DecoderApp').resolve()
    if seal['programs']!={'EncoderApp':sha(enc),'DecoderApp':sha(dec)} or '-DJVET_BJUT_TS_R79=1' not in seal['inputs']['compiler_features']:raise ValueError('wrong R79 build')
    rows=[]
    for r in data:
        n=r['name'];m,b=read_arm(folder(n),'reference');frames=m['signature']['frames'];s=a.streams/n/'selected_79.bin';d=w/n;d.mkdir(exist_ok=True);ck=d/'received.json';log=d/'decode.log';diag=d/'decode.stderr'
        if sha(s)!=r['selected'] or sha(b/'stream.bin')!=r['reference']:raise ValueError('different paid candidate')
        md,rd=check_log(b/'encode.log',frames,False,False);sig=dict(stream=r['selected'],decoder=sha(dec),anchor=r['reference'])
        if not ck.exists():
            with log.open('wb') as f,diag.open('wb') as e:subprocess.run([str(dec),'-b',str(s)],stdout=f,stderr=e,env=dict(environment(),TS_R79_REPORT='1'),check=True)
            if check_log(log,frames,True,True)[0]!=md:raise ValueError('unaccepted reconstruction after slice switching')
            actual=[tuple(map(int,ln.split()[1:])) for ln in diag.read_text().splitlines() if ln.startswith('R79_SLICE ')]
            if actual!=list(enumerate(pairs[n])):raise ValueError('the receiver did not derive the same flags from the file')
            sync_files([log,diag]);publish(ck,json.dumps(dict(inputs=sig,normal_log=sha(log),flags=sha(diag)),indent=2)+'\n')
        else:
            rec=json.loads(ck.read_text())
            if rec['inputs']!=sig or rec['normal_log']!=sha(log) or rec['flags']!=sha(diag):raise ValueError('old readback changed')
        native=''
        if n in a.normal_encode:
            code=d/'active_encode.json'
            if code.exists():
                rec=json.loads(code.read_text());dest=d/rec['attempt']
                if sha(dest/'stream.bin')!=r['selected'] or sha(dest/'encode.log')!=rec['log']:raise ValueError('changed normal R79 output')
            else:
                dest=Path(tempfile.mkdtemp(prefix='active_',dir=d));flags=d/'encoder_choices.txt'
                publish(flags,''.join(str(q)+'\n' for q in pairs[n]))
                cmd=list(m['encode']);cmd[0]=str(enc);cmd[cmd.index('-b')+1]=str(dest/'stream.bin')
                env=dict(environment(),TS_R79_MODE='7',TS_R79_CHOICES=str(flags))
                with (dest/'encode.log').open('xb') as fp,(dest/'encode.stderr').open('xb') as err:
                    subprocess.run(cmd,cwd=m['cwd'],env=env,stdout=fp,stderr=err,check=True,timeout=frames*240)
                own,crd=check_log(dest/'encode.log',frames,False,True)
                if own!=md or any(rd[i][1:]!=crd[i][1:] for i in rd) or sha(dest/'stream.bin')!=r['selected']:raise ValueError('normal R79 candidate differs from the charged optimum')
                sync_files(dest/k for k in ('stream.bin','encode.log','encode.stderr'))
                publish(code,json.dumps(dict(source=sha(b/'stream.bin'),candidate=r['selected'],encoder=sha(enc),attempt=dest.name,cmd=cmd,plan=sha(flags),log=sha(dest/'encode.log')),indent=2)+'\n')
            native=sha(code)
        rows.append(dict(name=n,frames=frames,receiver=sha(ck),chosen_joint=pairs[n].count(0),chosen_relative=pairs[n].count(1),normal_encoder=native))
    write_csv(out/'received.csv',rows);publish(out/'identity.json',json.dumps(dict(signed_source=sha(a.source/'identity.json'),seal=sha(a.seal/'ok.json'),
        coded_files=len(rows),normal_decoded_pictures=sum(r['frames'] for r in rows),normal_encoder_cases=a.normal_encode),indent=2)+'\n')


if __name__=='__main__':main()
