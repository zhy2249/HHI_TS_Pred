#!/usr/bin/env python3
"""Check signed amplitude transpositions, their inner syntax, and fixed-q J against exact native TS events."""
import argparse
import csv
import json
import subprocess
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder

SUMS=('tus','changed_tus','positions','changed','zeros','hits','opportunities','native','test','changed_passes')


def instrument(src):
    key='void CABACReader::residual_codingTS('
    if src.count(key)!=1:raise ValueError('TS entry changed')
    src=src.replace(key,f'#include "{ROOT}/scripts/ts_r49_probe.h"\n'+key)
    for native,probe in [('m_binDecoder.tsAudit=TsAudit::begin(tu,compID,getCtx());','m_binDecoder.tsAudit=TsR49::begin(tu,compID,getCtx());'),
                         ('TsAudit::end(tu,compID,getCtx());','TsR49::end(tu,compID,getCtx());')]:
        if src.count(native)!=1:raise ValueError('native TU signatures changed')
        src=src.replace(native,probe)
    return src


def collect(w,name):
    _,ref=read_arm(folder(name),'reference');dest=w/name;dest.mkdir(exist_ok=True);identity=dest/'identity.json'
    if identity.exists():
        v=json.loads(identity.read_text())
        if v['stream']!=sha(ref/'stream.bin') or v['decoder']!=sha(w/'DecoderApp') or v['pictures']!=sha(dest/'pictures.csv'):raise ValueError('wrong support population')
        return
    with (dest/'decode.log').open('w') as o:
        res=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=o,stderr=subprocess.PIPE,check=True,text=True)
    md5,rd=check_log(ref/'encode.log',32,False,False)
    if md5!=check_log(dest/'decode.log',32,True,True)[0]:raise ValueError('original anchor changed')
    rows=[];samples=[]
    for l in res.stderr.splitlines():
        if l.startswith('R49_P '):
            poc,c,mask,*vals=map(int,l[6:].split());d=dict(poc=poc,component=c,mask=mask,**dict(zip(SUMS,vals)))
            if not mask and (d['test']!=d['native'] or d['changed']):raise ValueError('control differs')
            rows.append(d)
        if l.startswith('R49_V '):samples.append(l[6:])
    if not rows:
        rows=[dict(poc=i,component=0,mask=m,**dict.fromkeys(SUMS,0)) for i in range(32) for m in range(16)]
    write_csv(dest/'pictures.csv',rows);path=dest/'states.txt';publish(path,'\n'.join(samples)+'\n')
    check=subprocess.check_output(['lake','env','lean','--run','CheckSupportSwap.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
    publish(identity,json.dumps(dict(name=name,decoder=sha(w/'DecoderApp'),stream=sha(ref/'stream.bin'),pictures=sha(dest/'pictures.csv'),
        bits=[int(x[0]) for x in rd.values()],lean=check,groups_with_witness=bool(samples),md5=len(md5)),indent=2)+'\n')


def points(w,names):
    out=[]
    for name in names:
        p=w/name;m=json.loads((p/'identity.json').read_text())
        if sha(p/'pictures.csv')!=m['pictures']:raise ValueError('data changed')
        events=list(csv.DictReader((p/'pictures.csv').open()))
        for first in (0,1):
            den=sum(m['bits'][first:])
            for mask in range(16):
                sub=[r for r in events if int(r['mask'])==mask and int(r['poc'])>=first]
                sums={k:sum(int(r[k]) for r in sub) for k in SUMS};d=sums['test']-sums['native']
                out.append(dict(name=name,first_poc=first,mask=mask,**sums,delta=d,picture_bits=den,pct=100*d/32768/den))
    return out


def choose(rows,names):
    from fractions import Fraction
    values=[]
    for mask in range(16):
        scores=[Fraction(z['delta'],z['picture_bits']) for z in rows if z['name'] in names and z['mask']==mask and z['first_poc']==0]
        values.append((sum(scores),max(scores),mask.bit_count(),mask))
    return min(values)[-1]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test']);p.add_argument('names',nargs='*')
    p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_reader(instrument((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),a.build.resolve(),w)
        for n in a.names:collect(w,n)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);names=TRAIN if a.action=='train' else a.names;rows=points(w,names)
    if a.action=='train':
        mask=choose(rows,names);p0=out/'frozen.json';publish(p0,json.dumps(dict(mask=mask,training=list(names)),indent=2)+'\n')
        selected=[dict(role='development',**r) for r in rows if r['mask']==mask]
        for n in names:
            rm=choose(rows,[z for z in names if z!=n]);selected.extend(dict(role='leave_one_out',**r) for r in rows if r['name']==n and r['mask']==rm)
    else:
        p0=a.frozen;mask=json.loads(p0.read_text())['mask'];selected=[dict(role='heldout',**r) for r in rows if r['mask']==mask]
    write_csv(out/'models.csv',rows);write_csv(out/'points.csv',selected)
    publish(out/'identity.json',json.dumps(dict(inputs={n:sha(w/n/'identity.json') for n in names},frozen=sha(p0)),indent=2)+'\n')


if __name__=='__main__':main()
