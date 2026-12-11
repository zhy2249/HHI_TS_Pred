#!/usr/bin/env python3
"""Compute the four-arm temporal contrast from matched native streams and check the first picture's exact history."""
import argparse
import csv
import json
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--out',required=True,type=Path)
    p.add_argument('--gated',type=Path,default=ROOT/'runs/ts_r57/active');p.add_argument('--full',type=Path,default=ROOT/'runs/ts_r54/active')
    p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r48/wire');a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    results=[];details=[];ids=[]
    for n in a.names:
        ref,aw=read_arm(folder(n),'reference');orig,rd=check_log(aw/'encode.log',32,False,False)
        wire=a.wire/n;wr=list(csv.DictReader((wire/'m12_picture_bits.csv').open()))
        if orig!=check_log(wire/'m12.decode.log',32,True,True)[0] or sha(wire/'wire_m0.bin')!=sha(aw/'stream.bin'):raise ValueError('R48-only control')
        sets={};pictures={}
        sets['N']=[(int(v['test_bits'])-int(v['anchor_bits']),0.,[0]*3) for v in wr];pictures['N']=orig
        for label,root,key in [('A',a.full,'r1_h0_m3_f32'),('I',a.gated,'p1_r1_h0_m3_f32'),('B',a.gated,'p2_r1_h0_m3_f32')]:
            path=root/n/key/'ok.json';m=json.loads(path.read_text());d=path.parent/m['attempt']
            if m['identity']['anchor']!=sha(aw/'stream.bin') or any(sha(d/f)!=v for f,v in m['outputs'].items()):raise ValueError('wrong temporal arm')
            ts=list(csv.DictReader((d/'pictures.csv').open()));em,rr=check_log(d/'encode.log',32,False,True)
            if em!=check_log(d/'decode.log',32,True,True)[0]:raise ValueError('bad temporal reconstruction')
            sets[label]=[(int(v['delta_R']),float(v['delta_D_equivalent_bits']),[int(v['SSE_'+c])-int(v['anchor_SSE_'+c]) for c in 'YUV']) for v in ts]
            pictures[label]=em
            ids.append(dict(name=n,arm=label,receipt=sha(path),encoded=sha(d/'stream.bin')))
        for x,y in [('A','I'),('B','N')]:
            if pictures[x][0]!=pictures[y][0] or sets[x][0]!=sets[y][0]:raise ValueError(f'initial history check failed {n} {x}/{y}')
        for i in range(32):
            N,I,B,A=[sets[g][i] for g in 'NIBA']
            interaction=(A[0]-I[0]-B[0]+N[0],A[1]-I[1]-B[1]+N[1],[A[2][k]-I[2][k]-B[2][k]+N[2][k] for k in range(3)])
            for g,v in [('N',N),('I',I),('B',B),('A',A),('interaction',interaction)]:
                details.append(dict(name=n,poc=i,arm=g,delta_R=v[0],D_equiv=v[1],delta_Y=v[2][0],delta_U=v[2][1],delta_V=v[2][2],anchor_bits=int(rd[i][0])))
        for g in ('N','I','B','A','interaction'):
            for start,end in [(0,32),(0,1),(1,9),(9,32)]:
                sub=[x for x in details if x['name']==n and x['arm']==g and start<=x['poc']<end]
                vals={k:sum(x[k] for x in sub) for k in ('delta_R','D_equiv','delta_Y','delta_U','delta_V','anchor_bits')}
                results.append(dict(name=n,arm=g,first_poc=start,end_poc_exclusive=end,**vals,J_pct=100*(vals['delta_R']+vals['D_equiv'])/vals['anchor_bits']))
    write_csv(out/'points.csv',results);write_csv(out/'pictures.csv',details);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
