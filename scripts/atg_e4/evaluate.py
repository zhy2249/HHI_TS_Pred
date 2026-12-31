"""Closed-loop finite re-emission of exactly one HHI CABAC substream per AU."""
import argparse
import csv
import hashlib
import json
import re
import struct
import subprocess
import os
from pathlib import Path

from archive import ROOT,DEFAULT,capture,sha

RUN=ROOT/'runs/atg_e4_20261214'
D={'BQSquare':(60,600),'BasketballPass':(50,500),'BlowingBubbles':(50,500),'RaceHorses':(30,300)}
QPS=(22,27,32,37)

def check(flag,msg):
    if not flag:raise ValueError(msg)

def escape(raw):
    out=bytearray()
    k=0
    for x in raw:
        if k==2 and x<=3:
            out.append(3)
            k=0
        k=0 if x else k+1
        out.append(x)
    return bytes(out)

def signal(raw,depth):
    if not depth:return raw
    v=int.from_bytes(raw,'big')
    k=(v&-v).bit_length()-1
    check(0<=k<8 and v>>(k+1)&1==0,'nonempty SPS extension or trailing bytes')
    # Replace the empty extension flag by 1, flags[7], table ID and RBSP stop.
    prefix=v>>(k+2)
    revision=0xe425 if depth==5 else 0xe410+depth
    w=((((prefix*2+1)*256+1)*65536+revision)*2+1)<<k
    return w.to_bytes(len(raw)+3,'big')

def rewrite(data,old,new,n,depth):
    units=re.split(b'(\\x00\\x00\\x00?\\x01)',data)
    check(units[0]==b'','expected Annex B')
    index=0
    counted=[0,0]
    sps=[0]*n
    vcl=[0]*n
    for j in range(2,len(units),2):
        unit=units[j]
        h=unit[0]
        ext=h&1
        if ext:check(unit[1]>>2==0,'multilayer not supported')
        typ=((h>>7)<<4)+(h&8)+(h>>1&3)+((unit[1]&2)<<1 if ext else 0)
        if typ in (5,6):continue
        counted[0]+=8*(len(units[j-1])+len(unit))
        if typ==17 or typ&8:
            head,ebsp=unit[:1+ext],unit[1+ext:]
            raw=ebsp.replace(b'\0\0\3',b'\0\0')
            check(escape(raw)==ebsp,'noncanonical EBSP')
            if typ==17:
                units[j]=head+escape(signal(raw,depth))
                sps[index]+=8*(len(units[j])-len(unit))
            else:
                oldp=(old/f'{index}.rbsp').read_bytes()
                newp=(new/f'{index}.rbsp').read_bytes()
                check(raw.endswith(oldp),f'CABAC length or zero word mismatch {index}')
                if depth==5:
                    check(len(raw)>len(oldp) and raw[-len(oldp)-1]!=0,'nonseparable header')
                units[j]=head+escape(raw[:-len(oldp)]+newp)
                vcl[index]=8*(len(units[j])-len(unit))
                index+=1
        counted[1]+=8*(len(units[j-1])+len(units[j]))
    check(index==n and (not depth or sum(sps)>0),'AU count or SPS')
    stream=b''.join(units)
    check(counted[1]-counted[0]==sum(vcl)+sum(sps)==8*(len(stream)-len(data)),'size mismatch')
    return stream,sps,vcl,counted

def observations(log,frames,partial=False):
    txt=log.read_text(errors='strict')
    check(all(s in txt for s in ('SignPred:4','WPP:0','Slices: 1','Tiles: 1x1')),'unsupported config '+str(log))
    poc=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',txt,re.M)
    check(len(poc)==frames and sorted(int(t[0]) for t in poc)==list(range(frames)),f'POCs {len(poc)} {log}')
    m=re.search(r'^\s*'+str(frames)+r'\s+a\s+([0-9.]+)\s+(?:[0-9.]+\s+){4}(\w+)\s+(\w+)\s+(\w+)',txt,re.M)

    def unhex(u):return struct.unpack('>d',bytes.fromhex(u.zfill(16)))[0]
    if partial:
        check(re.fullmatch(r'full_BQMall_q(27|32|37)_p(32|96|160)',log.parent.name) and m is None,'prefix name')
        return poc,sum(int(t[2]) for t in poc)*60/1000/frames,[sum(unhex(t[j+3]) for t in poc)/frames for j in range(3)]
    check(m is not None and 'Total Time:' in txt,'missing completed summary')
    psnr=[unhex(a) for a in m.groups()[1:]]
    check(max(abs(sum(unhex(item[j+3]) for item in poc)/frames-psnr[j]) for j in range(3))<1.e-9,'summary PSNR')
    return poc,float(m.group(1)),psnr

def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def evaluate(src,log,n,depth,dest,events=None,reader=None,audit=None,native=None,run=RUN,partial=False):
    dest.mkdir(exist_ok=True,parents=True)
    traces=dest/'captured'
    if events is None:events=dest/'current'
    if reader is None:reader=run/'DecoderTrace'
    current_reader=run/'DecoderTrace'
    if not (events/'identity.json').is_file() or json.loads((events/'identity.json').read_text())['stream']!=sha(src):
        capture(current_reader,src,events,n)
    info=json.loads((events/'identity.json').read_text())
    check(info['stream']==sha(src) and info['frames']==n,'capture identity')
    poc,rate,psnr=observations(log,n,partial)
    output=dest/'expected'
    output.mkdir(exist_ok=True)
    cmd=[run/'emit',events,str(n),str(depth),output]
    if audit is not None:cmd.append(audit)
    subprocess.run(cmd,check=True,cwd=ROOT)
    orig=src.read_bytes()
    data,sps,vcl,bits=rewrite(orig,events,output,n,depth)
    check(bits[0]==sum(int(x[2]) for x in poc),f'HHI accounting {bits[0]} {sum(int(x[2]) for x in poc)}')
    fps=round(rate*1000*n/bits[0])
    check(abs(bits[0]*fps/1000/n-rate)<0.000051,'rate')
    test=dest/'test.bin'
    test.write_bytes(data)
    if native is not None:
        check(native.read_bytes()==data,'offline and native HHI output differ')
        pp,rr,ss=observations(native.parent/'encode.log',n)
        check(ss==psnr and abs(bits[1]*fps/1000/n-rr)<0.000051,'native summary')
        for i,(u,v) in enumerate(zip(poc,pp)):
            check(u[:2]==v[:2] and u[3:]==v[3:] and int(v[2])-int(u[2])==vcl[i]+sps[i],'native picture')
    capture(reader,test,traces,n)
    for suffix in ('rbsp','ev'):
        for i in range(n):
            name=f'{i}.{suffix}'
            check((traces/name).read_bytes()==(output/name).read_bytes(),f'HHI mismatch {dest}/{name}')
    for path,dep in ((traces,depth),(events,0)):
        text=(path/'decode.log').read_text()
        if path==traces or info['reader']==sha(reader):
            check(f'ATG E4.1 SPS depth={dep}' in text,'SPS trace')
        check(all(t[-1] in text for t in poc),'decoded sample hash')
    with (output/'frames.csv').open() as file:
        rows=list(csv.DictReader(file))
    check(len(rows)==n,'frames')
    for i,x in enumerate(rows):
        check(int(x['index'])==i,'order')
        x.update(poc=poc[i][0],qp_pic=poc[i][1],bits0=int(poc[i][2]),bitst=int(poc[i][2])+sps[i]+vcl[i],
                 sps=sps[i],emulation=vcl[i]-int(x['payloadt'])+int(x['payload0']))
    save(dest/'detail.csv',rows)
    result=dict(original=sha(src),stream=sha(test),log=sha(log),reader=sha(reader),emitter=sha(run/'emit'),
                checked=True,partial=partial,depth=depth,frames=n,rate=[x*fps/n/1000 for x in bits],fps=fps,psnr=psnr,
                bits=bits,file_bits=[len(orig)*8,len(data)*8],native=native is not None,detail=sha(dest/'detail.csv'))
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(dest.relative_to(run),bits,'%.5f%%'%(100*(bits[1]/bits[0]-1)),'native' if native else 'replay',flush=True)
    return result

def cases(a):
    if a.set=='diagnostic':
        for seq in ('BasketballPass','BQSquare'):
            name=f'{seq}_s96_q27'
            if a.key and name not in a.key:continue
            src=a.inbox/name
            info=json.loads((a.inbox/'identity.json').read_text())['streams'][name]
            check(info['files']['Current.bin']==sha(src/'Current.bin') and info['files']['original.log']==sha(src/'original.log'),'archive')
            yield name,(src/'Current.bin',src/'original.log',32),{}
    if a.set=='archive':
        for line in (a.run/'split.txt').read_text().splitlines():
            name,group,n=line.split()
            if a.key and name not in a.key:continue
            base=a.inbox/name
            yield name,(base/'Current.bin',base/'original.log',int(n)),dict(events=a.run/'windows'/name,partial=name.startswith('full_'))
    if a.set=='native':
        for key in a.key:
            base=a.run/'native'/key
            n=int(re.search(r'_f(\d+)_',key).group(1))
            u,v=base/'d0',base/f'd{a.depth}'
            check((u/'decode.yuv').read_bytes()==(v/'decode.yuv').read_bytes(),'reconstructed YUV')
            check(sha(u/'audit.log')==sha(v/'audit.log'),'different search audits')
            yield key,(u/'stream.bin',u/'encode.log',n),dict(audit=u/'audit.log',native=v/'stream.bin')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--set',choices=['archive','diagnostic','native'],required=True)
    p.add_argument('--key',nargs='*',default=[])
    p.add_argument('--inbox',type=Path,default=DEFAULT)
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--depth',type=int,default=4)
    a=p.parse_args()
    a.run=a.run.resolve()
    done=[]
    for key,args,kwargs in cases(a):
        dest=a.run/'verified'/a.set/f'd{a.depth}'/key
        evaluate(*args,a.depth,dest,run=a.run,**kwargs)
        done.append(key)
    check(done and (not a.key or set(done)==set(a.key)),'key not found')
