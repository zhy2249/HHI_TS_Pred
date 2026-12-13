#!/usr/bin/env python3
"""Independent reception, paired CTU audit, and same-reconstruction physical price for short RA."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text, sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT, sha, git
from ts_r85_point import verify, load
from ts_r85_probe import AREA
from ts_r85_fit import data,measure


def paired(name,role):
    m,out=verify(AREA/'points'/name/role)
    identity=m['signature']
    if (identity['role']!=role or identity['frames'] not in (33,65) or identity['configuration']!='RA'
          or m['file_bytes']!=(out/'stream.bin').stat().st_size):
        raise ValueError('wrong or incomplete arm')
    n=identity['frames']
    pics,rd=check_log(out/'encode.log',n,False,role!='reference')
    if check_log(out/'decode.log',n,True,role!='reference')[0]!=pics:
        raise ValueError('decoder mismatch')
    if identity['tree'] != git('rev-parse', identity['revision']+':source'):
        raise ValueError('source tree does not match its registered revision')
    common={key:v for key,v in identity.items() if key not in ('revision','tree','role','programs')}
    return m,out,common,pics,rd


def receive(name,exe,work):
    m,base,sig,expected,rd=paired(name,'r82')
    mirror,wire=verify(work/name)
    stream=wire/'r85.bin'
    receipt=load(exe.parent/'identity.json')
    if (mirror['inputs']['stream']!=sha(base/'stream.bin') or receipt['programs']['DecoderApp']!=sha(exe)
        or mirror['delta']['total']!=8*(stream.stat().st_size-m['file_bytes'])):
        raise ValueError('wrong stream or receiver')
    folder=work/name/'received'
    folder.mkdir(parents=True,exist_ok=True)
    inputs=dict(decoder=sha(exe),wire=sha(work/name/'ok.json'),revision=receipt['revision'])
    if (folder/'ok.json').exists():
        if verify(folder)[0]['inputs']!=inputs:
            raise ValueError('use separate receiver folder')
    else:
        out=Path(tempfile.mkdtemp(prefix='native_',dir=folder))
        log=out/'decode.log'
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with log.open('xb') as f:
            subprocess.run([str(exe),'-b',str(stream)],stdout=f,stderr=subprocess.STDOUT,env=env,
                           cwd=m['cwd'],timeout=300,check=True)
        if ('TS R85 decoder compiled=1 enabled=1' not in log.read_text() or
              check_log(log,sig['frames'],True,True)[0]!=expected):
            raise ValueError('independent receiver diverged')
        sync_files([log])
        publish_text(folder/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,
                     outputs={log.name:sha(log)},pictures=len(expected)),indent=2)+'\n')
    return mirror,wire


def compare(name,work,include_current):
    m,base,sig,expected,rd=paired(name,'r82')
    w,wire=verify(work/name)
    received,path=verify(work/name/'received')
    if (received['inputs']['wire']!=sha(work/name/'ok.json') or
        check_log(path/'decode.log',sig['frames'],True,True)[0]!=expected):
        raise ValueError('not received')
    result=dict(name=name,frames=sig['frames'],poc_md5=len(expected),r82_bits=m['vcl_log_bits'],
                r82_bytes=m['file_bytes'],r85_bytes=w['bytes'],delta_q15=w['delta']['frac_q15'],
                interval_q15=w['delta']['interval_q15'],renorm=w['delta']['renorm'],
                flush=w['delta']['flush'],escape=w['delta']['escape'],sps=w['delta']['sps'],
                r85_delta_bits=w['delta']['total'])
    if include_current:
        a,orig,sg,pics,ref=paired(name,'reference')
        if sg!=sig or pics!=expected or list(ref)!=list(rd) or any(rd[k][1:]!=ref[k][1:] for k in rd):
            raise ValueError('reference is not fixed reconstruction')
        d=8*(m['file_bytes']-a['file_bytes'])
        if d!=m['vcl_log_bits']-a['vcl_log_bits']:
            raise ValueError('per-picture and file rate differ')
        result.update(current_bits=a['vcl_log_bits'],current_bytes=a['file_bytes'],r82_vs_current_bits=d,
                      r85_vs_current_bits=d+w['delta']['total'],
                      r85_vs_current_pct=(d+w['delta']['total'])*100/a['vcl_log_bits'])
    return result


def writer(name,work,model,dirout):
    c,p,sig,expected,rd=paired(name,'candidate')
    b,_,sig0,expected0,rd0=paired(name,'r82')
    m,wire=verify(work/name)
    if (m['inputs']['model']!=sha(model) or sig!=sig0 or expected!=expected0 or
          c['outputs']['stream.bin']!=sha(wire/'r85.bin') or any(rd[k][1:]!=rd0[k][1:] for k in rd)):
        raise ValueError('normal writer did not reproduce model, file and reconstruction')
    search={};final={}
    for ln in (p/'encode.stderr').read_text().splitlines():
        if ln.startswith('R85_SEARCH '):
            _,poc,addr,d,r,scale,j=ln.split()
            key=int(poc),int(addr)
            if key in search or not math.isclose(float(j),int(d)*float(scale)+int(r),rel_tol=1e-12):
                raise ValueError('CTU search cost mismatch')
            search[key]=(int(d),int(r),float(scale),float(j))
        if ln.startswith('R85_FINAL '):
            _,poc,addr,n,k,a,z,before,after=ln.split()
            key=int(poc),int(addr)
            if key in final or float(before)!=int(a) or float(after)!=int(z):
                raise ValueError('CTU syntax price mismatch')
            final[key]=(int(n),int(k),int(a),int(z))
    if set(search)!=set(final) or {x[0] for x in search}!=set(rd):
        raise ValueError('missing CTUs')
    _,events=data(AREA/'observed',name)
    masses=load(model)['masses']
    rows=[]
    for u in csv.DictReader((wire/'pictures.csv').open()):
        poc=int(u['poc'])
        v=measure((e for e in events if e.poc==poc),masses)
        costs=[final[key] for key in final if key[0]==poc]
        old=[search[key] for key in search if key[0]==poc]
        n,k,a,z=map(sum,zip(*costs))
        if [n,k,a,z]!=[v.get(t,0) for t in ('events','changed','r82_q15','corrected_q15')]:
            raise ValueError(f'observer and real CTU pairs disagree at {poc}')
        bits=int(rd[poc][0])-int(rd0[poc][0])
        if bits!=int(u['total']) or z-a!=int(u['frac_q15']):
            raise ValueError('POC rate differs')
        rows.append(dict(poc=poc,ctus=len(old),events=n,changed=k,search_D=sum(x[0] for x in old),
                         search_R_q15=sum(x[1] for x in old),search_J_per_lambda=sum(x[3] for x in old)/32768,
                         r82_skip_q15=a,r85_skip_q15=z,delta_local_J_per_lambda=(z-a)/32768,
                         delta_file_J_per_lambda=bits,win=sum(z<a for _,_,a,z in costs),
                         loss=sum(z>a for _,_,a,z in costs)))
    if sum(u['delta_file_J_per_lambda'] for u in rows)!=8*(c['file_bytes']-b['file_bytes']):
        raise ValueError('writer file delta')
    dirout.mkdir(parents=True,exist_ok=True)
    write_csv(dirout/(name+'.csv'),rows)
    print(name,'CTU pairs',len(final),'identical file',c['outputs']['stream.bin'],flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['receive','compare','writer'])
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=AREA/'wire')
    p.add_argument('--bin',type=Path,default=AREA/'native')
    p.add_argument('--out',type=Path)
    p.add_argument('--model',type=Path)
    p.add_argument('--with-current',action='store_true')
    a=p.parse_args()
    rows=[];proof=[]
    for name in a.names:
        if a.mode=='receive':
            receive(name,a.bin.resolve()/'DecoderApp',a.work)
            print('received',name,flush=True)
        elif a.mode=='writer':
            writer(name,a.work,a.model,a.out)
        else:
            x=compare(name,a.work,a.with_current)
            print(x)
            rows.append(x)
            proof.append(dict(name=name,wire=load(a.work/name/'ok.json'),
                         received=load(a.work/name/'received/ok.json'),
                         receipts={k:sha(AREA/'points'/name/k/'ok.json') for k in
                                   (('r82','reference') if a.with_current else ('r82',))}))
    if rows:
        a.out.mkdir(exist_ok=True,parents=True)
        write_csv(a.out/'points.csv',rows)
        publish_text(a.out/'identity.json',json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    main()
