#!/usr/bin/env python3
"""Compare a previous-picture union bit plane with every actual spatial byte-grid query."""
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r61_reference import build
from ts_r62_zero import instrument as gates


def instrument(name,src):
    src=gates(name,src)
    if name=='CABACReader':
        key='TsR61::Scope temporalAmplitude(tu,compID);'
        if src.count(key)!=1:raise ValueError('missing coded-block scope')
        src=src.replace(key,'TsR74::Scope temporalAmplitude(tu,compID);')
    return '#define TS_R74_AUDIT 1\n'+src


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--bench',action='store_true',help='time real query and insertion schedules on the same hot input buffers')
    p.add_argument('--state',action='store_true',help='replay the R69 active interval and full next native model too')
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ)
    if a.state:
        fixed=ROOT/'docs/experiments/results/r62_zero/development';table=fixed/'table.txt'
        if sha(table)!=json.loads((fixed/'frozen.json').read_text())['table']:raise ValueError('changed frozen threshold model')
        env['HHI_R62_TABLE']=str(table)
    def patch(name,src):
        options=('TS_R62_FROZEN','TS_R63','TS_R65','TS_R68','TS_R69_DIRECT','TS_R74_STATE') if a.state else ()
        if a.bench:options+=('TS_R74_BENCH',)
        return ''.join(f'#define {k} 1\n' for k in options)+instrument(name,src)
    if not (w/'DecoderApp').exists():build(a.build.resolve(),w,patch)
    rows=[];points=[];ids=[];states=[];timings=[]
    for n in a.names:
        m,ref=read_arm(folder(n),'reference');frames=m['signature']['frames'];d=w/n;d.mkdir(exist_ok=True);log=d/'decode.log'
        with log.open('w') as fp:proc=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=fp,stderr=subprocess.PIPE,text=True,check=True,env=env)
        if check_log(log,frames,True,True)[0]!=check_log(ref/'encode.log',frames,False,False)[0]:raise ValueError('different real gate history')
        samples=[];data=[]
        for ln in proc.stderr.splitlines():
            if ln.startswith('R74_V '):samples.append(ln[6:])
            if ln.startswith('R74_TIME '):
                i,reps,queries,marks,old,new,store=map(int,ln.split()[1:])
                timings.append(dict(name=n,poc=i,repeats=reps,real_queries=queries,real_insertions=marks,
                    direct_cpu_ns=old/reps,word_query_cpu_ns=new/reps,word_write_cpu_ns=store/reps,
                    query_plus_write_change_ns=(new+store-old)/reps))
            if ln.startswith('R74_S '):
                i,f,events,changed,swap=map(int,ln.split()[1:]);states.append(dict(name=n,poc=i,family=f,events=events,changed=changed,mps_changes=swap))
            if ln.startswith('R74_P '):
                i,f,num,sites,words,nz,narrow,zero=map(int,ln.split()[1:]);data.append(dict(name=n,poc=i,role=f,queries=num,sites=sites,words=words,ones=nz,narrow=narrow,all_zero=zero))
        rows+=data
        for role in range(3):
            z=[v for v in data if v['role']==role];counts={k:sum(v[k] for v in z) for k in ('queries','sites','words','ones','narrow','all_zero')}
            points.append(dict(name=n,role=('skip_union','root_union','mark_current')[role],**counts,sites_per_word=counts['sites']/max(1,counts['words'])))
        file=d/'masks.txt';publish(file,'\n'.join(samples)+'\n');proof=subprocess.check_output(['lake','env','lean','--run','CheckSupportWords.lean',str(file)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(name=n,stream=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),hash=sha(log),native_trace=hashlib.sha256(proc.stderr.encode()).hexdigest(),frames=frames,lean=proof))
    if a.bench:
        if not timings:raise ValueError('no timings from matched rectangles')
        write_csv(out/'hot_pictures.csv',timings)
        totals=[]
        for n in a.names:
            z=[v for v in timings if v['name']==n];cost={k:sum(v[k] for v in z) for k in ('direct_cpu_ns','word_query_cpu_ns','word_write_cpu_ns','query_plus_write_change_ns')}
            totals.append(dict(name=n,measured_pictures=len(z),**cost,query_plus_write_ratio=(cost['word_query_cpu_ns']+cost['word_write_cpu_ns'])/cost['direct_cpu_ns']))
        write_csv(out/'hot_totals.csv',totals)
    if a.state:
        if not states or not sum(z['changed'] for z in states):raise ValueError('no changed gate state tested')
        write_csv(out/'transitions.csv',states)
    write_csv(out/'pictures.csv',rows);write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
