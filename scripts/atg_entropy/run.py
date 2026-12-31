"""Recode only authenticated HHI samples. No video encoder or scheduler involved."""
import argparse
import csv
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUTS = {
 'AI':(1, 'd9312ee79417f9352fb6363e9b2506cc8da51e86a0752589ae3fbd2703d21c78'),
 'LB':(5, '1d37a72e65c8b0485adad0fbd0b7447d8cde858322dd84a16530e18c3e8cd279'),
 'RA':(5, 'fead525607287d4575cfa0a689aeb6d476ccc210103726c116111034b37d08e8'),
}
VALIDATION = {
 'BQMall_s256_q22':(32,'03dff4eadc53cbd943117bbada34824dfb66c19d51c70fdca9b1ad2080882b1b'),
 'PartyScene_s96_q27':(32,'5a25119cf425ed02f63a031bf3471dd65f70a97e035ea43f52fbf8c7273fd730'),
 'KristenAndSara_s256_q32':(32,'5ddd76ae328444cc9c59924988ee547fd6cdda277ba239fd8481812a189c5b91'),
 'FourPeople_s352_q37':(32,'03dd2f911af6f8dc543ae86b23894ca39c0bdacda57bcf5675bc7a46845163c5'),
}
BLIND={
 'RaceHorsesC_s128_q32':(32,'d152090f3a8ab62ba482bf359eb1be86d927cc507814a953171b9169b813e3ae'),
 'Johnny_s192_q32':(32,'a525268214c2074e71937ad8a3ff8cc3484afeb9f1d6031f3770abd2f26d38d7'),
 'BQSquare_s96_q27':(32,'c71c42cd0317bec645780ba24c207527d0c1dfd7f30311cef7d0da6d4d917f94'),
}
BLIND_METHODS=('ac32-mid','q15-lift','eq-lift','eq-mid','q15-flat')
HOLD_METHODS=('ac32','rans32','eq-absorb','q15-absorb','q15-flat','q15-pool',
              'ac32-mid','q15-lift','q15-lift-linear','eq-lift','eq-mid','absorb-trm')
KEYS='profile bins packets ideal allocated divergence raw back passive frontier support written physical loss finalD maxPatch terminal restored flipped'.split()


def check(condition, note):
    if not condition:
        raise ValueError(note)


def save(dest, rows):
    with dest.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def escape(s):
    b=bytearray()
    zeros=0
    for x in s:
        if zeros==2 and x<=3:
            b.append(3)
            zeros=0
        zeros=0 if x else zeros+1
        b.append(x)
    return bytes(b)


def replace(stream,pairs):
    units=re.split(b'(\\x00\\x00\\x00?\\x01)',stream)
    index=0
    for j in range(2,len(units),2):
        if index==len(pairs):
            break
        old,new=pairs[index]
        raw=units[j].replace(b'\0\0\3',b'\0\0')
        if not raw.endswith(old):
            continue
        check(escape(raw)==units[j],'noncanonical emulation prevention')
        units[j]=escape(raw[:-len(old)]+new)
        index+=1
    check(index==len(pairs),'cannot localize all entropy payloads')
    return b''.join(units)


def decode(out, mode, stream, dest, frames):
    dest.mkdir(exist_ok=True,parents=True)
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','GEOM_'))}
    env.update(GEOM_MODE=mode,GEOM_DIR=str(dest))
    log=dest/'decoder.log'
    with log.open('wb') as f:
        rc=subprocess.run([out/'DecoderGeom','-b',stream],stdout=f,stderr=subprocess.STDOUT,
                          cwd=ROOT,env=env,check=False)
    text=log.read_text(encoding='utf-8',errors='replace')
    check(rc.returncode==0 and 'TS_FIXED_PREDICTOR=current' in text and text.count('(OK)')==frames,
          'decoding failure: '+str(log))
    result=re.findall(r'POC\s+(\d+).*?\[MD5:([^\]]+)\]',text)
    check(len(result)==frames and len(list(dest.glob('*.ev')))==frames,'unexpected frame count')
    return result


def run_case(out, inputs, case, detailed, summary):
    held=case not in INPUTS
    frames,digest=(BLIND if case in BLIND else (VALIDATION if held else INPUTS))[case]
    original=inputs/case/'Current.bin' if held else inputs/(case+'.ts.bin')
    methods=BLIND_METHODS if case in BLIND else (HOLD_METHODS if held else ())
    data=original.read_bytes()
    check(sha256(data).hexdigest()==digest,'input identity')
    work=out/case
    md5=decode(out,'capture',original,work,frames)
    old=[]
    sets={}
    for i in range(frames):
        events=work/f'{i}.ev'
        old.append((work/f'{i}.rbsp').read_bytes())
        job=subprocess.run([out/'encode',events,work/str(i),*methods],text=True,stdout=subprocess.PIPE,check=False)
        check(job.returncode==0,'entropy encoder')
        for line in job.stdout.splitlines():
            row=dict(zip(KEYS,line.split(),strict=True))
            if row['profile'].startswith(('ac32','rans32','eq-mid')):
                for field in 'allocated divergence raw back passive frontier support loss finalD maxPatch terminal restored flipped'.split():
                    row[field]=''
            detailed.append(dict(case=case,substream=i,poc=md5[i][0],original_bits=len(old[i])*8,**row))
            key=row['profile']
            coded=(work/f'{i}.{key}').read_bytes()
            check(len(coded)==1+int(row['physical'])//8,'size mismatch')
            sets.setdefault(key,[]).append(coded)
    if held:
        check(set(sets)==set(methods),'validation methods')
    for key,streams in sets.items():
        check(len(streams)==frames,'unexpected packet count')
        stream=replace(data,list(zip(old,streams)))
        path=work/(key+'.bin')
        path.write_bytes(stream)
        dest=work/key
        result=decode(out,'read',path,dest,frames)
        check(result==md5,'picture hash mismatch')
        for i in range(frames):
            name=str(i)+'.ev'
            check((dest/name).read_bytes()==(work/name).read_bytes(),'event mismatch')
        before=sum(map(len,old))
        after=sum(map(len,streams))
        summary.append(dict(case=case,profile=key,frames=frames,original=len(data),coded=len(stream),
                            delta=len(stream)-len(data),payload_old=before,payload_new=after,
                            headers=frames,escape_delta=len(stream)-len(data)-after+before,
                            match_md5=frames,match_trace=frames,sha256=sha256(stream).hexdigest()))
        print(case,key,len(data),len(stream),len(stream)-len(data),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--inputs',type=Path,default=ROOT/'runs/retrained_cabac_anchor_20261211/bugfix-anchor-rfndzl3f')
    parser.add_argument('--validation',type=Path,help='directory of four separately verified Current samples')
    parser.add_argument('--blind',action='store_true',help='final three-case check (requires --validation)')
    args=parser.parse_args()
    if args.blind and not args.validation:
        parser.error('--blind needs --validation pointing to the input directory')
    out=args.out.resolve()
    rows,results=[],[]
    if args.validation:
        args.inputs=args.validation
    for case in (BLIND if args.blind else (VALIDATION if args.validation else INPUTS)):
        run_case(out,args.inputs.resolve(),case,rows,results)
    prefix='blind_' if args.blind else ('validation_' if args.validation else '')
    save(out/(prefix+'substreams.csv'),rows)
    save(out/(prefix+'streams.csv'),results)


if __name__=='__main__':
    main()
