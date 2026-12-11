#!/usr/bin/env python3
"""Summarize explicitly registered fixed-reconstruction operating points and four-QP curves without filling missing QPs."""
import argparse
import csv
import json
import re
import statistics
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_fixed_quality_bridge import value
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_r69_full import PANEL


def csv_rows(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))


def register(registry,key,row,fields):
    if key in registry and any(registry[key][k]!=row[k] for k in fields):
        raise ValueError(f'different signed records at {key}')
    registry[key]=row


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wire',type=Path,required=True);p.add_argument('--reports',nargs='+',type=Path,required=True)
    p.add_argument('--verified',nargs='+',type=Path,required=True);p.add_argument('--curve',action='append',default=[])
    p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    classes={n:g for g,names in PANEL.items() for n in names}
    wires={};signatures={};receivers={}
    for dr in a.reports:
        file=dr/'wire.csv';signatures[str(file)]=sha(file)
        for row in csv_rows(file):
            if int(row['mask'])!=28 or row['sequence'] not in classes:continue
            frames=int(row['segments'])
            n=f"{row['sequence']}_s{row['start']}_q{row['qp']}"+('' if frames==32 else f'_f{frames}')
            register(wires,n,row,('segments','stream_sha','anchor_picture_bits','file_delta_bits'))
    for dr in a.verified:
        file=dr/'checked.csv';idfile=dr/'identity.json';ident=json.loads(idfile.read_text());signatures[str(file)]=sha(file)
        for row in csv_rows(file):
            if int(row['mask'])==28:
                row['log_path']=str(Path(ident['logs'])/row['name']/'decode_28.log')
                register(receivers,row['name'],row,('stream','decoded_pics','file_delta_bits'))
    points=[]
    for n,wire in sorted(wires.items()):
        check=receivers[n];m,b=read_arm(folder(n),'reference');s=m['signature'];frames=s['frames'];stream=a.wire/n/'wire_m28.bin';native=b/'stream.bin'
        if (wire['stream_sha']!=check['stream'] or check['stream']!=sha(stream) or sha(a.wire/n/'wire_m0.bin')!=sha(native) or
            int(check['decoded_pics'])!=frames or int(wire['file_delta_bits'])!=8*(stream.stat().st_size-native.stat().st_size)):
            raise ValueError('unmatched coded case '+n)
        log=Path(check['log_path']);native_hash,rd=check_log(b/'encode.log',frames,False,False)
        if sha(log)!=check['native_log'] or native_hash!=check_log(log,frames,True,True)[0]:raise ValueError('unverified reconstruction '+n)
        first=sum(int(i[0]) for i in rd.values());change=int(wire['file_delta_bits']);name=wire['sequence']
        if first!=int(wire['anchor_picture_bits']):raise ValueError('different CTC denominator')
        cfg=next(Path(k) for k in s['identity'] if k.endswith('/'+name+'.cfg'))
        fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',cfg.read_text(),re.M)[1])
        data=dict(name=n,sequence=name,group=classes[name],start=s['start'],qp=s['qp'],frames=frames,anchor_bits=first,
             delta_R_bits=change,equivalent_J_pct=100*change/first,anchor_kbps=first*fps/frames/1000,candidate_kbps=(first+change)*fps/frames/1000)
        for i,c in enumerate('YUV',1):
            q=sum(value(row[i]) for row in rd.values())/frames
            data['anchor_'+c+'_dB']=q;data['candidate_'+c+'_dB']=q
        data.update(source_stream=sha(native),candidate_stream=check['stream']);points.append(data)
    curves={}
    for arg in a.curve:
        n,dr=arg.split('=',1);dr=Path(dr);srcs=json.loads((dr/'identity.json').read_text())['source']
        chosen=[v for v in points if v['sequence']==n and v['name'] in {s['case'] for s in srcs}]
        if len(chosen)!=4 or {v['qp'] for v in chosen}!={22,27,32,37} or len({(v['frames'],v['start']) for v in chosen})!=1:
            raise ValueError('wrong named four-QP curve')
        if any(not any(s['case']==v['name'] and s['decoded_recode']==v['candidate_stream'] and s['stream']==v['source_stream'] for s in srcs) for v in chosen):
            raise ValueError('curve does not come from these verified points')
        curves[n]={v['horizon']:v for v in csv_rows(dr/'integral.csv')};signatures[str(dr/'integral.csv')]=sha(dr/'integral.csv')
    groups=[]
    for n,g in classes.items():
        r=[v for v in points if v['sequence']==n];row=dict(sequence=n,group=g,observed_points=len(r),
            observed_QPs=' '.join(map(str,sorted({v['qp'] for v in r}))),observed_starts=' '.join(map(str,sorted({v['start'] for v in r}))),
            flagsame_d0=len(r),measured_min_J_pct=min(v['equivalent_J_pct'] for v in r) if r else None,
            measured_max_J_pct=max(v['equivalent_J_pct'] for v in r) if r else None)
        for tag in ('observed','stratified_projection'):
            for c in ('Y','U','V','weighted'):row[tag+'_'+c]=float(curves[n][tag][c]) if n in curves else None
        groups.append(row)
    write_csv(out/'operating_points.csv',points);write_csv(out/'sequence_panel.csv',groups)
    publish(out/'identity.json',json.dumps(dict(scope='actual paired 32/64-picture coding J and confirmed RD knots; full-picture counts are separate',
        distinct_cases=len(points),verified_pictures=sum(v['frames'] for v in points),complete_32f_curves=sorted(curves),
        subset_weighted_mean={k:statistics.mean(float(v[k]['weighted']) for v in curves.values()) for k in ('observed','stratified_projection')} if curves else {},
        sources=signatures),indent=2)+'\n')


if __name__=='__main__':main()
