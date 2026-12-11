#!/usr/bin/env python3
"""Measure terminal-syndrome capacity and matched survivor J without another RDOQ call or a changed anchor decision."""
import argparse
import csv
import fcntl
import gzip
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r46_boundary import build_decoder

NAMES=('considered','valid','eligible','aligned','changed','test_hides','trellis_delta','original_prices','aligned_prices','edit_count')


def census(w,name):
    _,ref=read_arm(folder(name),'reference');d=w/name;d.mkdir(exist_ok=True);receipt=d/'identity.json'
    if receipt.exists():
        info=json.loads(receipt.read_text())
        if info['decoder']!=sha(w/'DecoderApp') or info['stream']!=sha(ref/'stream.bin') or info['pictures']!=sha(d/'pictures.csv'):raise ValueError('stale terminal census')
        return
    with (d/'decode.log').open('w') as o:
        rr=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=o,stderr=subprocess.PIPE,text=True,check=True)
    md,rd=check_log(ref/'encode.log',32,False,False)
    if md!=check_log(d/'decode.log',32,True,True)[0]:raise ValueError('terminal decoder reconstruction')
    rows=[];v=[]
    for l in rr.stderr.splitlines():
        if l.startswith('R52_P '):
            poc,c,mode,pred,aligned,count,price,amp,last,rank=map(int,l[6:].split())
            rows.append(dict(poc=poc,component=c,dq=mode,predicted=pred,aligned=aligned,count=count,price=price,amplitude=amp,last_position=last,rank=rank))
        if l.startswith('R52_V '):v.append(l[6:])
    if not rows:raise ValueError('empty transmission scope')
    write_csv(d/'pictures.csv',rows);file=d/'states.txt';publish(file,'\n'.join(v)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckTerminalSign.lean',str(file)],cwd=ROOT/'lean',text=True).strip()
    publish(receipt,json.dumps(dict(name=name,stream=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),pictures=sha(d/'pictures.csv'),
        bits=[int(v[0]) for v in rd.values()],lean=lean,md5=len(md)),indent=2)+'\n')


def scan_shadow(w,name,enc,censusroot):
    record,ref=read_arm(folder(name),'reference');case=w/name;case.mkdir(parents=True,exist_ok=True);ok=case/'ok.json'
    binary=sha(enc);stem=sha(ref/'stream.bin')
    with (case/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if ok.exists():
            saved=json.loads(ok.read_text());out=case/saved['attempt']
            if saved['encoder']!=binary or saved['anchor']!=stem or any(sha(out/k)!=v for k,v in saved['hashes'].items()):raise ValueError('stale terminal shadow')
            return
        out=None
        for previous in sorted(case.glob('attempt_*/plan.json')):
            candidate=previous.parent;v=json.loads(previous.read_text())
            if (v.get('encoder')==binary and v.get('anchor')==stem and (candidate/'trace.log').is_file() and
                (candidate/'stream.bin').is_file() and sha(candidate/'stream.bin')==stem):
                out=candidate;plan=v;break
        if out is None:
            out=Path(tempfile.mkdtemp(prefix='attempt_',dir=case));cmd=list(record['encode']);cmd[0]=str(enc)
            stream=out/'stream.bin';cmd[cmd.index('-b')+1]=str(stream);env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
            plan=dict(name=name,attempt=out.name,encoder=binary,anchor=stem,anchor_commit=record['signature']['anchor'],command=cmd,
                      cpu_affinity=sorted(os.sched_getaffinity(0)),cwd=record['cwd'],TS_R52_AUDIT='1',TS_R52_PICTURE_J='1')
            (out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
            with (out/'encode.log').open('xb') as o,(out/'trace.log').open('xb') as err:
                subprocess.run(cmd,cwd=record['cwd'],env={**env,'TS_R52_AUDIT':'1','TS_R48_MODE':'0','TS_R52_PICTURE_J':'1'},stdout=o,stderr=err,check=True,timeout=7200)
        trace=out/'trace.log';stream=out/'stream.bin'
        md,rd=check_log(out/'encode.log',32,False,True);am,ar=check_log(ref/'encode.log',32,False,False)
        if sha(stream)!=stem or md!=am or rd!=ar:raise ValueError('shadow changed Current output')
        refCensus=censusroot/name;ci=json.loads((refCensus/'identity.json').read_text())
        if ci['stream']!=stem or sha(refCensus/'pictures.csv')!=ci['pictures']:raise ValueError('independent terminal census differs')
        measured=list(csv.DictReader((refCensus/'pictures.csv').open()))
        pics=[];paths=[];ed=[];native_rd=[]
        for line in trace.read_text().splitlines():
            if line.startswith('R52_RD '):
                _,i,c,width,height,sse,lam=line.split()
                native_rd.append(dict(poc=int(i),component=int(c),width=int(width),height=int(height),sse=int(sse),lambda_hex=lam))
            if line.startswith('R52_FINAL '):
                poc,c,mode,elig,*v=map(int,line.split()[1:])
                pics.append(dict(poc=poc,component=c,dq=mode,original_eligible=elig,**dict(zip(NAMES,v))))
            if line.startswith(('R52_A ','R52_T ')):paths.append(line[4:])
            if line.startswith('R52_EDIT '):ed.append(line[9:])
        if not pics:raise ValueError('no committed DQ metadata')
        count=0
        for poc in rd:
            for c in range(3):
                a=[v for v in measured if int(v['poc'])==poc and int(v['component'])==c]
                b=[v for v in pics if v['poc']==poc and v['component']==c and v['original_eligible']]
                want=sum(int(v['count']) for v in a)
                if sum(v['considered'] for v in b)!=want:raise ValueError(f'committed TU census mismatch {poc}/{c}')
                if sum(v['valid'] for v in b)==want:
                    if sum(v['original_prices'] for v in b)!=sum(int(v['price']) for v in a):raise ValueError('native removed sign cost mismatch')
                count+=want
        write_csv(out/'pictures.csv',pics);wf=out/'survivors.txt';publish(wf,'\n'.join(paths)+'\n')
        checked=subprocess.check_output(['lake','env','lean','--run','CheckTerminalSurvivors.lean',str(wf)],cwd=ROOT/'lean',text=True).strip()
        delta=out/'edits.txt.gz';delta.write_bytes(gzip.compress(('\n'.join(ed)+'\n').encode(),mtime=0))
        if len(ed)!=sum(v['changed'] for v in pics):raise ValueError('missing selected sparse differences')
        compressed=out/'trace.log.gz';compressed.write_bytes(gzip.compress(trace.read_bytes(),mtime=0));trace.unlink()
        plan.update(md5=len(md),identified_eligible=count,lean=checked,hashes={f:sha(out/f) for f in
             ('plan.json','encode.log','stream.bin','pictures.csv','survivors.txt','edits.txt.gz','trace.log.gz')})
        if native_rd:
            if len({(v['poc'],v['component']) for v in native_rd})!=96:raise ValueError('incomplete original RD extra')
            write_csv(out/'native_rd.csv',native_rd);plan['hashes']['native_rd.csv']=sha(out/'native_rd.csv')
        rec=out/'receipt.json';rec.write_text(json.dumps(plan,indent=2)+'\n');os.link(rec,ok)
        print(name,'real shadow',count,checked,flush=True)


def report(w,names,out,shadow):
    points=[];ids=[]
    for name in names:
        _,ref=read_arm(folder(name),'reference');_,rd=check_log(ref/'encode.log',32,False,False)
        receipt=w/name/('ok.json' if shadow else 'identity.json');m=json.loads(receipt.read_text())
        f=w/name/m['attempt']/'pictures.csv' if shadow else w/name/'pictures.csv'
        if sha(f)!=(m['hashes']['pictures.csv'] if shadow else m['pictures']):raise ValueError('invalid final population')
        pop=list(csv.DictReader(f.open()))
        for start in (0,1):
            den=sum(int(v[0]) for i,v in rd.items() if i>=start)
            for c in (-1,0,1,2):
                v=[q for q in pop if int(q['poc'])>=start and (c<0 or int(q['component'])==c)]
                if shadow:
                    s={k:sum(int(z[k]) for z in v) for k in NAMES}
                    points.append(dict(name=name,first_poc=start,component=c,picture_bits=den,**s,
                               DQ_objective_pct=100*s['trellis_delta']/32768/den,
                               anchor_aligned_saving_pct=-100*s['aligned_prices']/32768/den))
                else:
                    n=sum(int(z['count']) for z in v);a=sum(int(z['count']) for z in v if z['aligned']=='1')
                    whole=sum(int(z['price']) for z in v);paid=sum(int(z['price']) for z in v if z['aligned']=='1')
                    points.append(dict(name=name,first_poc=start,component=c,picture_bits=den,eligible=n,aligned=a,all_sign_frac=whole,
                           aligned_sign_frac=paid,aligned_saving_pct=-100*paid/32768/den,all_saved_ignoring_constraint_pct=-100*whole/32768/den))
        ids.append(dict(name=name,receipt=sha(receipt),table=sha(f)))
    write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['census','shadow','report-census','report-shadow'])
    p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path)
    p.add_argument('--census',type=Path,default=ROOT/'runs/ts_r52/census');p.add_argument('--encoder',type=Path,default=ROOT/'build/r52-audit/bin/EncoderApp')
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='census':
        if not (w/'DecoderApp').is_file():build_decoder(a.build.resolve(),w,['TS_R52_CENSUS'])
        for n in a.names:census(w,n)
    elif a.action=='shadow':
        for n in a.names:scan_shadow(w,n,a.encoder.resolve(),a.census.resolve())
    else:
        out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);report(w,a.names,out,a.action=='report-shadow')


if __name__=='__main__':main()
