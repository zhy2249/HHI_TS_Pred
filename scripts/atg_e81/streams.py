#!/usr/bin/env python3
"""Fixed E8 cohorts. Read existing Current streams only. Never run EncoderApp."""
import os,sys,re,json,hashlib,subprocess,argparse
from pathlib import Path

TRAIN=[(n,x,q) for n,x,qs in [
    ('BasketballDrill',192,[22,27,32,37]),('KristenAndSara',256,[22,27,32,37]),
    ('Johnny',192,[32]),('Johnny',560,[22]),('PartyScene',96,[27,32,37])] for q in qs]
DEV=[('BQMall',256,q) for q in (22,32)]
TEST=[(n,x,q) for n,x in [('RaceHorsesC',32),('FourPeople',96)] for q in (27,37)]
MOVE=[(n,x,q) for n,x in [('BasketballDrill',64),('PartyScene',16),('BQMall',64),
                            ('Johnny',64),('KristenAndSara',64)] for q in (27,37)]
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

def read(prog,src,dest,N,env_extra=None):
    env={k:v for k,v in os.environ.items() if not k.startswith(('E8_','GEOM_','TS_','HHI_ATG_'))}
    env.update(E8_DIR=str(dest.resolve()))
    if env_extra:env.update(env_extra)
    dest.mkdir(exist_ok=True,parents=True)
    log=dest/'read.log'
    with log.open('wb') as out:
        ret=subprocess.run([str(prog.resolve()),'-b',str(src.resolve())],cwd=dest,env=env,stdout=out,stderr=subprocess.STDOUT)
    text=log.read_text(errors='replace')
    if ret.returncode or text.count('(OK)')!=N or 'TS_FIXED_PREDICTOR=current' not in text:
        raise RuntimeError((str(src),text[-700:]))
    md5=re.findall(r'\[MD5:([0-9a-fA-F]{32},[0-9a-fA-F]{32},[0-9a-fA-F]{32}),\(OK\)\]',text)
    assert len(md5)==N and len(list(dest.glob('*.ev')))==N
    return md5

def casekey(k):
    title,s,q=k
    return f"{title}_s{s}_q{q}"
def roots(group,k,e4,inbox):
    name=casekey(k)
    if group in ('fit','dev'):
        return inbox/name/'Current.bin',e4/'windows'/name
    title,s,q=k
    return e4/f"ce/LB_{title}_s{s}_f32_q{q}/d0/stream.bin",e4/'verified/CE/d4'/name/'current'
def manifest(root,step):
    ls=[]
    for role,cases in [('fit',TRAIN),('dev',DEV),('test',TEST),('move',MOVE)]:
        if step=='develop' and role in ('test','move'):continue
        for c in cases:ls.append((role,c))
    return ls
def extract(root,e4,inbox,step):
    if step=='confirm':assert (root/'lock.json').is_file()
    events=[];prog=root/'observed/pathReader'
    reader=sha(prog.read_bytes())
    for role,k in manifest(root,step):
        name=casekey(k);dest=root/'data'/name;dest.mkdir(parents=True,exist_ok=True)
        path,prior=roots(role,k,e4,inbox)
        origin=json.loads((prior/'identity.json').read_text())
        full=path.read_bytes()
        assert sha(full)==origin['stream'],path
        meta=dict(role=role,case=name,frames=8,stream=origin['stream'],prog=reader)
        data=prefix(full,8);source=dest/'input.bin';meta['input']=sha(data);meta['bits']=count(data)
        marker=dest/'ready.json'
        if marker.is_file() and json.loads(marker.read_text())['identity']==meta:
            saved=json.loads(marker.read_text())
            assert sha(source.read_bytes())==meta['input']
        else:
            source.write_bytes(data)
            md5=read(prog,source,dest,8)
            saved=dict(identity=meta,md5=md5,hashes={})
        for i in range(8):
            for suffix in ('ev','rbsp','view','gates'):
                rel=f'{i}.{suffix}'
                if suffix=='gates' and not (dest/rel).exists(): (dest/rel).touch()
                x=(dest/rel).read_bytes()
                if suffix in ('ev','rbsp'):
                    assert x==(prior/rel).read_bytes(),(name,rel,len(x))
                else:assert len(x)%(88 if suffix=='view' else 24)==0
                h=sha(x)
                if rel in saved['hashes']:assert h==saved['hashes'][rel]
                saved['hashes'][rel]=h
        marker.write_text(json.dumps(saved,indent=2)+'\n')
        print(role,name,meta['bits'],'verified',flush=True)
        events.append(saved)
    (root/(step+'.json')).write_text(json.dumps(events,indent=2)+'\n')
    (root/(step+'.txt')).write_text(''.join(f"{m['identity']['role']} {m['identity']['case']} 8\n" for m in events))

if __name__=='__main__':
    if not __debug__:raise ValueError("enable assertions")
    cli=argparse.ArgumentParser()
    cli.add_argument('root',type=Path);cli.add_argument('archive',type=Path)
    cli.add_argument('inbox',type=Path);cli.add_argument('step',choices=['develop','confirm'])
    a=cli.parse_args()
    extract(a.root,a.archive,a.inbox,a.step)
