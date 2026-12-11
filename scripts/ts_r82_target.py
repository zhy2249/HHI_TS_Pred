#!/usr/bin/env python3
"""Separate two-history occupancy prediction from the actual skip decision using completed native CTUs."""
import argparse
from collections import Counter
import gzip
import json
import math
import os
from pathlib import Path
import re
import struct
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_grid_fit import native_table
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_r80_rank import insert_once
from ts_r81_transition import collector

PACK=struct.Struct('=17i')
QP=re.compile(r'^POC\s+(\d+)\s+.*?\bTId:\s*(\d+).*?\bQP\s+(-?\d+)\s*\)',re.M)


def inputs(name):
    if name.startswith('full_'):
        r=ROOT/'runs/ts_r76';dest=r/name;f=dest/'ok.json';m=json.loads(f.read_text());source=dest/m['attempt']
        if m['kind']!='prefix_of_full_normal_reference' or any(sha(source/k)!=v for k,v in m['files'].items()):
            raise ValueError('invalid officially captured continuous reference')
        active=next(p for p in (r/'wire_69_compact'/name,r/'wire_69'/name) if (p/'wire_m28.bin').is_file())
        frames=m['identity']['frames']
    else:
        dest=folder(name);m,source=read_arm(dest,'reference');f=dest/'reference/ok.json'
        active=ROOT/'runs/ts_r69/wire'/name;frames=m['signature']['frames']
    if sha(active/'wire_m0.bin')!=sha(source/'stream.bin'):raise ValueError('registered native reference files differ')
    return source,active/'wire_m28.bin',frames,sha(f)


def build(work):
    header=(ROOT/'scripts/ts_r81_transition.h').read_text()
    key='  FILE *output;'
    header=insert_once(header,key,key+'\n  std::vector<std::pair<Sites,std::array<int32_t,16>>> pending;')
    key='    CHECK(std::fwrite(event.data(),sizeof(int32_t),event.size(),output)!=event.size(),"transition observer pipe closed");'
    header=insert_once(header,key,'    pending.emplace_back(region,event);')
    key='};\ninline thread_local TransitionObservation'
    header=insert_once(header,key,(ROOT/'scripts/ts_r82_ctu_target.h').read_text()+'\n'+key)
    path=work/'Observer.h';publish(path,header)
    return collector(work,path,True)


def sign(x):
    return (x>0)-(x<0)


def score_targets(targets,path):
    improvements=[[],[]];wins=[0,0];losses=[0,0];sites=0;events=0
    with path.open('w') as out:
        for (z,a,b,o,next_count,trend),cnt in sorted(targets.items()):
            n=z+a+b+o;first=a+o;older=b+o
            mult=(z+a+1)*(b+o+1);den=2*(n+2)*mult
            base=2*(first+1)*mult;avg=(first+older+2)*mult
            projected=(n-first+1)*(2*a+1)*(older+1)+(first+1)*(2*o+1)*(n-older+1)
            if sign(projected-base)!=trend:raise ValueError('native direction differs from exact continuous model')
            better=[]
            for j,p in enumerate((projected,avg)):
                change=(p-base)*(2*next_count*den-n*(p+base))
                better.append(sign(change))
                improvements[j].append(cnt*change/(den*den))
                wins[j]+=cnt*(change>0);losses[j]+=cnt*(change<0)
            out.write(' '.join(map(str,(z,a,b,o,next_count,trend,*better,cnt)))+'\n')
            sites+=cnt*n;events+=cnt
    return dict(target_events=events,sites=sites,markov_Brier_reduction_per_site=math.fsum(improvements[0])/sites if sites else 0,
                average_Brier_reduction_per_site=math.fsum(improvements[1])/sites if sites else 0,
                markov_wins=wins[0],markov_losses=losses[0],average_wins=wins[1],average_losses=losses[1])


def collect(name,exe,w):
    anchor,stream,frames,receipt=inputs(name);m,rd=check_log(anchor/'encode.log',frames,False,False)
    picture={int(i):(int(t),int(q)) for i,t,q in QP.findall((anchor/'encode.log').read_text())}
    if set(picture)!=set(range(frames)):raise ValueError('missing native slice QP or temporal ID')
    d=w/name;d.mkdir(exist_ok=True);log=d/'decode.log';ok=d/'ok.json'
    signature=dict(anchor=receipt,active=sha(stream),observer=sha(exe))
    if ok.is_file():
        prev=json.loads(ok.read_text())
        if signature!=prev['signature'] or any(sha(d/k)!=v for k,v in prev['files'].items()):raise ValueError('stored CTU target changed')
        return prev
    hist=Counter();targets=Counter();joint=Counter();prices=native_table();histfile=d/'hist.csv.gz'
    r,t=os.pipe();env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))};env['HHI_R81_FD']=str(t)
    with log.open('wb') as fp:proc=subprocess.Popen([str(exe),'-b',str(stream)],env=env,pass_fds=(t,),stdout=fp,stderr=subprocess.STDOUT)
    os.close(t)
    try:
        with os.fdopen(r,'rb') as f:
            while packet:=f.read(PACK.size):
                poc,n,valid,z,a,b,o,first,older,trend,band,raw,row,bit,paid,old,next_count=PACK.unpack(packet)
                if prices[row,bit]!=paid or prices[raw,bit]!=old or not 0<=next_count<=n:raise ValueError('native price or target field disagrees')
                if valid:
                    if n!=z+a+b+o or first!=a+o or older!=b+o:raise ValueError('prior grid marginals disagree')
                    targets[z,a,b,o,next_count,trend]+=1
                tid,qp=picture[poc];drift=sign(first-older)
                hist[poc,tid,qp,band,n.bit_length()-1,row,valid,drift,trend,bit]+=1
                joint[bit,int(next_count>0)]+=1
        if proc.wait():raise ValueError('normal decoder failed while measuring the realised support')
    finally:
        if proc.poll() is None:proc.terminate();proc.wait()
    if m!=check_log(log,frames,True,False)[0]:raise ValueError('captured native R69 image differs')
    with histfile.open('wb') as rawfile,gzip.GzipFile(filename='',mode='wb',fileobj=rawfile,mtime=0) as f:
        f.write(b'poc,tid,qp,band,log2_area,row,valid,drift,trend,bit,count\n')
        for key,count in sorted(hist.items()):f.write((','.join(map(str,(*key,count)))+'\n').encode())
    targetfile=d/'targets.txt';scores=score_targets(targets,targetfile)
    proof=subprocess.check_output(['lake','env','lean','--run','CheckSupportTarget.lean',str(targetfile)],cwd=ROOT/'lean',text=True).strip()
    files={k:sha(d/k) for k in ('hist.csv.gz','targets.txt','decode.log')};sync_files(d/k for k in files)
    result=dict(name=name,frames=frames,signature=signature,lean=proof,files=files,native_bits=sum(int(x[0]) for x in rd.values()),
        gates=sum(joint.values()),skip_zero=joint[1,0],skip_with_support=joint[1,1],nonskip_zero=joint[0,0],nonskip_nonzero=joint[0,1],**scores)
    publish(ok,json.dumps(result,indent=2)+'\n');return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True);exe=build(w)
    rec=[collect(n,exe,w) for n in a.names]
    write_csv(out/'targets.csv',[{k:v for k,v in x.items() if k not in ('signature','lean','files')} for x in rec])
    publish(out/'identity.json',json.dumps(dict(collector=sha(w/'collector/identity.json'),observations=[
            dict(name=k['name'],receipt=sha(w/k['name']/'ok.json'),lean=k['lean']) for k in rec]),indent=2)+'\n')


if __name__=='__main__':
    main()
