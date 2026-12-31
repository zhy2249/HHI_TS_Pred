#!/usr/bin/env python3
"""Fixed E8 cohorts. Read existing Current streams only. Never run EncoderApp."""
import os,sys,re,json,hashlib,subprocess,argparse
from pathlib import Path

def sha(b):return hashlib.sha256(b).hexdigest()
def typ(u):
    h=u[0]
    return ((h>>7)<<4)+(h&8)+(h>>1&3)+((u[1]&2)<<1 if (h&1) else 0)
def nal(data):
    a=re.split(b'(\x00\x00\x00?\x01)',data)
    assert not a[0]
    return [(a[j-1],a[j]) for j in range(2,len(a),2)]
def prefix(data,n):
    out=bytearray();k=0
    for pre,u in nal(data):
        t=typ(u)
        if k>=n and t not in (5,6):break
        out+=pre+u
        k+=int(bool(t&8))
    assert k==n
    return bytes(out)
def count(data):return sum(8*(len(a)+len(b)) for a,b in nal(data) if typ(b) not in (5,6))
def escape(raw):
    x=bytearray();z=0
    for b in raw:
        if z==2 and b<=3:x.append(3);z=0
        x.append(b);z=0 if b else z+1
    return bytes(x)
def rewrite(data,old,new,N):
    out=bytearray();j=0;prices=[]
    for pre,u in nal(data):
        if typ(u)&8:
            head=u[:1+(u[0]&1)];body=u[len(head):]
            raw=body.replace(b'\x00\x00\x03',b'\x00\x00')
            assert escape(raw)==body
            z=(old/f'{j}.rbsp').read_bytes();k=(new/f'{j}.rbsp').read_bytes()
            assert raw.endswith(z)
            test=head+escape(raw[:-len(z)]+k)
            prices.append(8*(len(u)-len(test)))
            u=test;j+=1
        out+=pre+u
    assert j==N and sum(prices)==count(data)-count(out)
    return bytes(out),prices

