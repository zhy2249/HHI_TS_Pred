#!/usr/bin/env python3
"""Measure an actual paid per-picture choice between two state-compatible delayed-sign probability tables."""
import argparse
import csv
import json
import re
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_r76_prefix import VCL
from ts_wire_replay import add_flags,escape,unescape


def split_file(file):
    data=re.split(b'(\x00\x00(?:\x00)?\x01)',file.read_bytes())
    return data[0],list(zip(data[1::2],data[2::2]))


def type_of(nal):
    h=nal[0];w=1+(h&1)
    return ((h>>7)<<4)+(h&8)+(((nal[1]>>1)&1)<<2 if h&1 else 0)+((h>>1)&3),w


def insert(header,b):
    if not header or not header[-1]:raise ValueError('missing native header alignment marker')
    last=header[-1];trailing=(last&-last).bit_length()-1;start=last>>(trailing+1)
    if trailing:
        post=trailing-1;word=((start*2+b)*2+1)<<post;new=header[:-1]+bytes([word])
    else:
        post=7;word=((start*2+b)*2+1)<<post;new=header[:-1]+word.to_bytes(2,'big')
    payload_bits=8*len(header)-1-trailing
    if len(new)!=(payload_bits+9)//8:raise ValueError('wrong native alignment fee')
    return new,(payload_bits,last,trailing,b,len(header),len(new),word,post)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    points=[];pictures=[];ids=[]
    for n in a.names:
        m,base=read_arm(folder(n),'reference');frames=m['signature']['frames'];_,rd=check_log(base/'encode.log',frames,False,False);d=w/n;d.mkdir(exist_ok=True)
        paths=[ROOT/f'runs/ts_r{v}/wire'/n for v in (69,72)];reference=base/'stream.bin'
        for q in paths:
            if sha(q/'wire_m0.bin')!=sha(reference):raise ValueError('different original input')
        streams=[reference,*[q/'wire_m28.bin' for q in paths]]
        info=[split_file(s) for s in streams];prefix,nals=info[0];alternatives=[x[1] for x in info[1:]]
        if any(len(v)!=len(nals) for v in alternatives) or any(x[0]!=prefix for x in info):raise ValueError('different NAL layout')
        chosen=bytearray(prefix);fixed=[bytearray(prefix),bytearray(prefix)];poc=0;rows=[];cert=[];headerDelta=0
        for i,(start,nal) in enumerate(nals):
            t,h=type_of(nal);parts=[v[i][1] for v in alternatives]
            if any(v[i][0]!=start or type_of(part)!=(t,h) or part[:h]!=nal[:h] for v,part in zip(alternatives,parts)):
                raise ValueError('different actual NAL headers')
            if t==17:
                rb=unescape(nal[h:])
                legacy=[nal[:h]+escape(add_flags(rb,28,prof)) for prof in ('joint_online','joint_reduced')]
                if legacy!=parts:raise ValueError('unverified frozen SPS')
                payload=nal[:h]+escape(add_flags(rb,28,'slice_choice'))
                headerDelta+=8*(len(payload)-len(nal));chosen.extend(start+payload)
                for data in fixed:data.extend(start+payload)
            elif t in VCL:
                rbs=list(map(lambda x:unescape(x[h:]),parts))
                segs=[(q/f'segment_{poc:06}_m28.bin').read_bytes() for q in paths]
                if any(not rb.endswith(seg) for rb,seg in zip(rbs,segs)):raise ValueError('wrong private CABAC boundary')
                headers=[rb[:-len(seg)] for rb,seg in zip(rbs,segs)]
                if headers[0]!=headers[1]:raise ValueError('picture/entry syntax differs between sign models')
                charged=[];wits=[]
                for j,seg in enumerate(segs):
                    padded,wit=insert(headers[j],j);ebsp=nal[:h]+escape(padded+seg);charged.append(ebsp);wits.append(wit)
                pick=int(len(charged[1])<=len(charged[0]));chosen.extend(start+charged[pick])
                for data,payload in zip(fixed,charged):data.extend(start+payload)
                for z in wits:cert.append(' '.join(map(str,[*z,len(charged[0]),len(charged[1]),pick])))
                winner=len(charged[pick]);free=min(map(len,parts))
                rows.append(dict(name=n,poc=poc,choice=pick,alignment_zeros=wits[0][2],anchor_bits=int(rd[poc][0]),
                    native_vcl_bytes=len(nal),R69_vcl_bytes=len(parts[0]),R72_vcl_bytes=len(parts[1]),free_oracle_bytes=free,
                    paid_R69_bytes=len(charged[0]),paid_R72_bytes=len(charged[1]),chosen_bytes=winner,
                    paid_delta_bits=8*(winner-len(nal))+headerDelta,sps_delta=headerDelta))
                poc+=1;headerDelta=0
            else:
                if parts!=[nal,nal]:raise ValueError('nonslice syntax differs')
                chosen.extend(start+nal)
                for data in fixed:data.extend(start+nal)
        if poc!=frames or headerDelta:raise ValueError('incomplete state-compatible slice choice')
        candidate=d/'selected_79.bin'
        if candidate.exists():
            if candidate.read_bytes()!=chosen:raise ValueError('changed selected stream')
        else:candidate.write_bytes(chosen)
        qsize=len(reference.read_bytes());den=sum(int(v[0]) for v in rd.values());delta=8*(len(chosen)-qsize)
        if sum(v['paid_delta_bits'] for v in rows)!=delta:raise ValueError('new full file does not add up')
        costs=[s.stat().st_size for s in streams[1:]]
        n69=sum(1 for r in rows if r['choice']==0)
        f=d/'native_headers.txt';publish(f,'\n'.join(cert)+'\n')
        proof=subprocess.check_output(['lake','env','lean','--run','CheckPictureSelector.lean',str(f)],cwd=ROOT/'lean',text=True).strip()
        publish(d/'choices.txt','\n'.join(str(x['choice']) for x in rows)+'\n')
        points.append(dict(name=n,frames=frames,picture_bits=den,choose_joint=n69,choose_relative=frames-n69,header_grows=sum(r['alignment_zeros']==0 for r in rows),
            anchor_file_bytes=qsize,R69_bits=8*(costs[0]-qsize),R72_bits=8*(costs[1]-qsize),R69_fixed_paid=8*(len(fixed[0])-qsize),
            R72_fixed_paid=8*(len(fixed[1])-qsize),selected_bits=delta,extra_vs_better_fixed_bits=8*(len(chosen)-min(costs)),
            paid_length_pct=100*delta/den,receiver='pending'))
        pictures+=rows;ids.append(dict(name=n,reference=sha(reference),joint=sha(streams[1]),relative=sha(streams[2]),selected=sha(candidate),lean=proof))
    write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
