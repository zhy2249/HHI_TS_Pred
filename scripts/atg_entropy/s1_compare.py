"""Reuse the frozen S1 experiment, once with joint and once with chain coding."""
import argparse
import ctypes as ct
from hashlib import sha256
import json
from math import log2
from pathlib import Path
import sys

import numpy as np

from run import ROOT, save, check

sys.path.insert(0,str(ROOT/'scripts'))
import atg_sign_theory as ref
from atg_boundary_probe import signs


def load(directory):
    lib=ct.CDLL(str(directory/'joint.so'))
    u,p=ct.c_uint32,ct.c_void_p
    lib.joint_encode.argtypes=[p,u,p,u,p,u,p]
    lib.joint_start.argtypes=[p,u,u]
    lib.joint_start.restype=p
    lib.joint_read.argtypes=[p,p,u]
    lib.joint_end.argtypes=[p]
    return lib


def sample(path,refrow):
    n=240*416
    with path.open('rb') as f:
        a=f.read(n)
        f.seek(3*n//2)
        b=f.read(n)
    check(sha256(a+b).hexdigest()==refrow['luma_sha256'],'S1 input mismatch')
    prev,curr=[np.frombuffer(s,np.uint8).astype(float).reshape(240,416) for s in (a,b)]
    idx=np.arange(8)
    dct=.5*np.cos(np.pi*(2*idx+1)*idx[:,None]/16)
    dct[0]=np.sqrt(1/8)
    pairs=[signs(prev,curr,y,x,dct) for y in range(8,233,16) for x in range(8,409,16)]
    zs,xs=zip(*(e for e in pairs if e is not None))
    check(len(xs)==refrow['eligible'],'eligible count')
    return zs,xs


class Model:
    def __init__(self):
        self.count=[[0,0],[0,0]]
        self.score=np.zeros(10)

    def predict(self,cost):
        order=sorted(ref.SPACE,key=cost.__getitem__)
        words=sorted(ref.SPACE,key=int.bit_count)
        self.maps=[ref.anchor(cost), [words[order.index(s)] for s in ref.SPACE]]
        rows=[ref.weights(cost,16<<j) for j in range(7)]+[[1]*16]
        for (n0,n1),mapping in zip(self.count,self.maps):
            p=(n1+.5)/(n0+n1+1)
            rows.append([p**x.bit_count()*(1-p)**(4-x.bit_count()) for x in mapping])
        mat=np.array(rows,dtype=float)
        mat/=mat.sum(axis=1,keepdims=True)
        self.mat=mat
        w=np.exp(self.score.min()-self.score)
        w/=w.sum()
        full=[1+int(100000007*v) for v in (w@mat).tolist()]
        _,d,e,q=ref.project(full,tolerance=1e-12)
        dist=ref.finite_distribution(q,d,e)
        change=[x for r in ref.rectangles(d,e) for x in r]
        masses=[int(dist[x]*(1<<48)) for x in change]
        check(sum(masses)==1<<48,'inexact grid')
        return {'rounded':(full,list(ref.SPACE)), 'kl12':(masses,change)}

    def commit(self,x):
        self.score-=np.log(self.mat[:,x])
        for c,mapping in zip(self.count,self.maps):
            a=mapping[x].bit_count()
            c[0]+=4-a
            c[1]+=a


def iterate(weights,radix,exchange):
    start=0
    width=16//radix
    while width:
        row=[sum(weights[start+i*width:start+(i+1)*width]) for i in range(radix)]
        symbol=exchange(row,width)
        check(0<=symbol<radix,'invalid symbol')
        start+=width*symbol
        width//=radix
    return start


def evaluate(refrow,data,dirpath,lib):
    z,truth=data
    model=Model()
    names=[(name,radix) for name in ['rounded','kl12'] for radix in (2,16)]
    streams={key:([],[]) for key in names}
    for cost,x in zip(z,truth):
        predictions=model.predict(cost)
        for name,radix in names:
            rows,xs=streams[name,radix]
            weights,order=predictions[name]
            index=order.index(x)

            def emit(row,width):
                rows.append(row)
                xs.append((index//width)%radix)
                return xs[-1]
            check(iterate(weights,radix,emit)==index,'representation')
        model.commit(x)
    stats=[]
    decoders={}
    for name,radix in names:
        rows,xs=streams[name,radix]
        mat=np.array(rows,dtype=np.uint64)
        words=np.array(xs,dtype=np.uint8)
        buf=np.empty(len(xs)*6+64,dtype=np.uint8)
        report=np.empty(7,dtype=np.float64)
        count=lib.joint_encode(mat.ctypes.data,radix,words.ctypes.data,len(xs),buf.ctypes.data,
                               len(buf),report.ctypes.data)
        check(count>0,'joint encoder')
        payload=buf[:count].tobytes()
        tag=f"{refrow['sequence']}.{name}.{radix}"
        (dirpath/tag).write_bytes(payload)
        decoders[name,radix]=lib.joint_start(payload,count,radix)
        check(decoders[name,radix],'joint decoder init')
        check(abs(report[0]-refrow['ideal_bits'][name])<1e-7,'S1 ideal mismatch')
        stats.append(dict(sequence=refrow['sequence'],model=name,radix=radix,
                          words=len(xs),groups=len(truth),ideal=report[0],allocated=report[1],loss=report[2],
                          fragments=int(report[3]),frontier=int(report[4]),written=int(report[5]),
                          bits=8*count,sha256=sha256(payload).hexdigest()))
    # Distinct causal state per decoder. Do not use encoded event tables again.
    del streams,mat,words,model
    sources={key:Model() for key in names}
    reconstructed={key:[] for key in names}
    for cost in z:
        for name,radix in names:
            predictor=sources[name,radix]
            weights,order=predictor.predict(cost)[name]

            def read(row,width):
                masses=np.array(row,dtype=np.uint64)
                return lib.joint_read(decoders[name,radix],masses.ctypes.data,radix)
            x=order[iterate(weights,radix,read)]
            predictor.commit(x)
            reconstructed[name,radix].append(x)
    for key,decoder in decoders.items():
        check(lib.joint_end(decoder)==0 and tuple(reconstructed[key])==truth,'joint decode')
    return stats


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--videos',type=Path,default=Path.home()/'videos/classD')
    args=parser.parse_args()
    dest=args.out.resolve()
    lib=load(dest)
    prior=json.loads((ROOT/'docs/experiments/results/atg_sign_20261214/boundary.json').read_text(encoding='utf-8'))
    results=[]
    for row in prior:
        results+=evaluate(row,sample(args.videos/(row['sequence']+'.yuv'),row),dest,lib)
    save(dest/'s1.csv',results)
    print('matched',sum(r['eligible'] for r in prior),'groups under two models and two representations')
