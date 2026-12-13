#!/usr/bin/env python3
"""Replay actual R114 header resets and score changes, then check decoder-instance control boundaries."""
import argparse
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
import re
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import verify
from ts_r85_verify import paired
from ts_r113_bet import advance
from ts_r114_build import WORK

INITIAL=5*32768


class Witness:
    def __init__(self,fp):
        self.fp=fp
        self.history={}
        self.pictures=self.resets=self.events=0
        self.types=Counter()
        self.active=False
        self.key=None

    def reset(self):
        self.history.clear()
        self.active=False
        print(0,file=self.fp)

    def header(self,layer,tid,nal,enabled=True):
        self.types[nal]+=1
        rasl=nal=='RASL'
        rap=nal in ('CRA','IDR_N_LP','IDR_W_RADL')
        stsa=nal=='STSA'
        self.key=(layer,tid,rasl)
        self.active=enabled
        if not tid or not enabled or rap or stsa:
            self.history={k:v for k,v in self.history.items() if k[0]!=layer or k[1]<tid}
            self.resets+=1
        self.pictures+=1
        print(1,layer,tid,int(rasl),int(enabled),int(rap),int(stsa),file=self.fp)

    def bin(self,up,b,c,score=None):
        if not self.active:raise ValueError('off state')
        key=(*self.key,up)
        before=self.history.get(key,INITIAL)
        if score is not None and score!=before:raise ValueError('different layer history')
        after=advance(before,b-c)
        print(2,int(up),before,b,c,after,file=self.fp)
        self.history[key]=after
        self.events+=1

    def check(self):
        return f'pictures={self.pictures} resets={self.resets} events={self.events}'


def actual(w,name):
    _,src,_,pics,_=paired(name,'reference')
    m,path=verify(WORK/'wire/budget'/name)
    if m['inputs']['r109']!=sha(ROOT/'runs/ts_r109/fixed/v109'/name/'ok.json'):
        raise ValueError('mismatched intervention')
    states=gzip.decompress((path/'states.gz').read_bytes())
    log=(src/'encode.log').read_text()
    parts=re.findall(r'^POC\s+(\d+)\s+LId:\s*(\d+)\s+TId:\s*(\d+)\s*\(\s*(\w+),',log,re.M)
    if list(pics)!=[int(t[0]) for t in parts]:raise ValueError('POC not in coding order')
    records=[tuple(map(int,t.split()[1:])) for t in states.splitlines()]
    counts=Counter(r[0] for r in records)
    index=0
    w.reset()
    for pp,layer,tt,nal in parts:
        poc=int(pp);tid=int(tt)
        w.header(int(layer),tid,nal)
        for _ in range(counts[poc]):
            r=records[index];index+=1
            if (poc,tid)!=r[:2]:raise ValueError('unassigned event')
            base,full,y=r[4],r[5],r[9]
            w.bin(full>base,PRICE[base][y],PRICE[full][y],r[-1])
    if index!=len(records):raise ValueError('unobserved symbols')
    return sha(path.parent/'ok.json')


def synthetic(w):
    # Independent state test only. There is no sequence or codec execution in this part.
    w.reset()
    for layer in (0,63):
        w.header(layer,0,'IDR_N_LP')
        for tid in range(1,7):
            for nal in ('TRAIL','RASL'):
                w.header(layer,tid,nal)
                for up in (False,True):
                    w.bin(up,1+layer+tid,3+int(up))
    for nal,layer,tid,active in [('STSA',0,4,True),('TRAIL',63,6,True),('TRAIL',0,6,True),
        ('RASL',0,3,True),('TRAIL',0,3,True),('TRAIL',63,4,False),('TRAIL',63,4,True),
        ('CRA',0,0,True),('RASL',0,1,True),('TRAIL',0,1,True),('TRAIL',63,1,True)]:
        w.header(layer,tid,nal,active)
        if active:
            w.bin(True,1000,13)
            w.bin(False,15,1)


def test(names,exe):
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        file=Path(temp)/'witness'
        with file.open('x') as fp:
            w=Witness(fp)
            sources={name:actual(w,name) for name in names}
            if not names:synthetic(w)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckLayerReset.lean',str(file)],
                           cwd=ROOT/'lean',text=True).strip()
        if checked!=w.check():raise ValueError(checked)
        if exe is not None:
            result=subprocess.check_output([str(exe.resolve()),str(file)],text=True).strip()
            if result!=checked:raise ValueError(result)
        print(checked,flush=True)
        return dict(inputs=sources,checked=checked,proof=sha(file),pictures_by_nal=w.types)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--exe',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if len(set(a.names))!=len(a.names):p.error('duplicate')
    info=dict(actual=test(a.names,a.exe),synthetic=test([],a.exe),
         checker=sha(ROOT/'lean/CheckLayerReset.lean'),model=sha(ROOT/'lean/TSPred/LayerReset.lean'),
         executable=sha(a.exe) if a.exe else None,header=sha(ROOT/'source/Lib/CommonLib/TsBracketHistory.h'))
    a.out.mkdir(exist_ok=True,parents=True)
    publish_text(a.out/'reset.json',json.dumps(info,indent=2)+'\n')
