#!/usr/bin/env python3
"""Capture hash-closed pictures from a real continuous encode, then compare entropy syntax on exactly those pictures."""
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from check_bugfix_anchor import check_log,MD5
from ts_durable_result import sync_directory,sync_files
from ts_full_live import actual_processes
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder
from ts_wire_replay import escape,unescape,run_case

START=re.compile(b'\x00\x00(?:\x00)?\x01')
VCL={8,9,10,11,24,25,26,27}


class NotYet(Exception):pass


def read_visible(path):
    with path.open('rb') as f:return f.read(os.fstat(f.fileno()).st_size)


def suffix_hash(rbsp):
    off=0;hashes=[]
    while off<len(rbsp):
        if rbsp[off]==0x80 and not any(rbsp[off+1:]):break
        vals=[]
        for _ in range(2):
            value=0
            while off<len(rbsp) and rbsp[off]==255:value+=255;off+=1
            if off>=len(rbsp):raise ValueError('incomplete delimitated SEI header')
            value+=rbsp[off];off+=1;vals.append(value)
        kind,n=vals
        if off+n>len(rbsp):raise ValueError('SEI size exceeds closed NAL')
        pay=rbsp[off:off+n];off+=n
        if kind==132:
            if len(pay)!=50 or pay[:2]!=b'\0\0':raise ValueError('unexpected decoded picture hash type or component count')
            hashes.append(','.join(pay[j:j+16].hex() for j in (2,18,34)))
    if off>=len(rbsp) or rbsp[off]!=0x80 or any(rbsp[off+1:]) or len(hashes)>1:raise ValueError('noncanonical C/E suffix SEI')
    return hashes[0] if hashes else None


def boundary(blob,sealed):
    matches=list(START.finditer(blob))
    if not matches:return 0,[],[]
    lead=matches[0].start()
    if any(blob[:lead]):raise ValueError('invalid Annex B preamble')
    tokens=[];images=[];open_pic=False
    for j,start in enumerate(matches):
        if j+1==len(matches) and not sealed:break
        end=matches[j+1].start() if j+1<len(matches) else len(blob)
        n=blob[start.end():end]
        if not n:raise ValueError('unexpected empty closed NAL')
        h=n[0];width=1+(h&1)
        if len(n)<width:raise ValueError('truncated NAL header')
        t=((h>>7)<<4)+(h&8)+(((n[1]>>1)&1)<<2 if h&1 else 0)+((h>>1)&3)
        if t in VCL:
            if open_pic:raise ValueError('requires one VCL and one decoded hash per LBeu picture')
            open_pic=True
        digest=None
        if t==6:
            rbsp=unescape(n[width:])
            if escape(rbsp)!=n[width:]:raise ValueError('noncanonical suffix escape bytes')
            digest=suffix_hash(rbsp)
            if digest:
                if not open_pic:raise ValueError('orphan decoded-picture hash')
                open_pic=False;images.append((end,digest,j+1))
        tokens.append((int(digest is not None),end-start.start()))
    return lead,tokens,images


def native_log_prefix(blob,k):
    end=0;hashes=[]
    for line in blob.splitlines(keepends=True):
        if not line.endswith(b'\n'):break
        end+=len(line)
        if not line.startswith(b'POC '):continue
        text=line.decode(errors='strict');p=re.match(r'^POC\s+(\d+)\s+',text);m=MD5.search(text)
        if not p or int(p[1])!=len(hashes) or not m:raise ValueError('unexpected native LBeu order or digest')
        hashes.append(m[1])
        if len(hashes)==k:return blob[:end],hashes
    raise NotYet(f'{len(hashes)} complete native picture records, requested {k}')


def source(args):
    if args.window:
        m,base=read_arm(folder(args.window),'reference');sig=m['signature']
        return base/'stream.bin',base/'encode.log',True,Path(m['decode'][0]),sig,dict(kind='sealed_native_window',receipt=sha(folder(args.window)/'reference/ok.json'))
    root=args.root.resolve();planfile=root/'plan.json';plan=json.loads(planfile.read_text());key=(args.name,args.qp,'reference')
    job=next(j for j in plan['planned_commands'] if (j['name'],j['qp'],j['role'])==key);arm=root/key[0]/f'qp{key[1]}'/key[2]
    active=actual_processes(root,plan).get(key);sealed=False
    completed=list(arm.glob('attempt_*/encode_done.json'))
    if getattr(args,'interrupted_stage',None):
        step=args.interrupted_stage.resolve();stream=step/'stream.bin';log=step/'encode.log'
        if step.parent.parent!=arm or not step.name.startswith('encode_') or not step.parent.name.startswith('attempt_'):
            raise ValueError('stage is outside the registered reference arm')
        manifest=sha(planfile)
        identity=json.loads((step.parent/'identity.json').read_text())
        if identity!=dict(plan_sha=manifest,name=key[0],qp=key[1],role=key[2]):
            raise ValueError('interrupted attempt does not match this full plan')
        actual=json.loads((step/'plan.json').read_text());cmd=list(job['encode']);cmd[cmd.index('-b')+1]=str(stream)
        if cmd!=actual['command'] or actual['environment']!=job['tool_environment'] or actual['cwd']!=job['cwd']:
            raise ValueError('interrupted official command or environment changed')
        seq=plan['sequences'][key[0]]
        inputs=[(cmd[0],plan['programs']['reference']['EncoderApp']),(seq['source'],seq['source_sha']),
                (seq['sequence_cfg'],seq['cfg_sha']),(plan['common_cfg'],plan['common_sha'])]
        if any(sha(Path(path))!=digest for path,digest in inputs):
            raise ValueError('interrupted source, binary or configuration identity changed')
        old_boot=actual.get('boot_id');proof=dict(stage_plan=sha(step/'plan.json'),attempt=sha(step.parent/'identity.json'))
        if args.observation:
            observed=json.loads(args.observation.read_text())
            witnesses=[v for v in observed['observed'] if v.get('stream')==str(stream) and v.get('stage')=='encode'
                       and v.get('source_binary')==inputs[0][1] and (v['name'],v['qp'],v['role'])==key]
            if len(witnesses)!=1 or observed['plan']!=manifest or old_boot not in (None,observed['boot_id']):
                raise ValueError('saved live observation does not identify this encoding')
            old_boot=observed['boot_id'];proof['live_observation']=sha(args.observation)
        if not old_boot or old_boot==Path('/proc/sys/kernel/random/boot_id').read_text().strip() or (active and active['stream']==str(stream)):
            raise ValueError('archival prefix requires an identified, ended kernel session')
        proof.update(interrupted_boot=old_boot,archived_stream=sha(stream),archived_log=sha(log))
    elif completed:
        if len(completed)!=1:raise ValueError('ambiguous signed full encoding')
        record=json.loads(completed[0].read_text());base=completed[0].parent;stream=base/record['stream'];log=base/record['log'];sealed=True
        if sha(stream)!=record['files'][record['stream']] or sha(log)!=record['files'][record['log']]:raise ValueError('signed native full source changed')
        proof=dict(stage=sha(completed[0]))
    elif active and active['stage']=='encode':
        stream=Path(active['stream']);log=stream.parent/'encode.log';actual=json.loads((stream.parent/'plan.json').read_text());cmd=list(job['encode'])
        cmd[cmd.index('-b')+1]=str(stream)
        if cmd!=actual['command'] or active['source_binary']!=plan['programs']['reference']['EncoderApp']:raise ValueError('different live official encoding')
        proof=dict(stage_plan=sha(stream.parent/'plan.json'),observed_pid=active['pid'],observed_boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    else:raise NotYet('no live or signed official encoding for this operating point')
    sig=dict(sequence=key[0],qp=key[1],start=0,frames=job['frames'])
    decoder=Path(job['decode'][0])
    if sha(decoder)!=plan['programs']['reference']['DecoderApp']:raise ValueError('wrong official decoder')
    proof.update(kind='prefix_of_full_normal_reference',plan=sha(planfile),native_stage=str(stream.parent))
    return stream,log,sealed,decoder,sig,proof


def capture(a):
    stream,log,closed,decoder,sig,prov=source(a);raw=read_visible(stream);lead,tokens,images=boundary(raw,closed)
    if len(images)<a.frames:raise NotYet(f'{len(images)} hash-closed pictures, requested {a.frames}')
    original,digests=native_log_prefix(read_visible(log),a.frames)
    if any(h!=v[1] for h,v in zip(digests,images[:a.frames])):raise ValueError('SEI contents do not match native encoder')
    cut,_,n_tokens=images[a.frames-1]
    if a.frames>=sig['frames'] and not (closed and cut==len(raw)):raise ValueError('use the signed complete full point for a complete sequence')
    label=('window_'+a.window if a.window else 'full_'+a.name+f'_q{a.qp}')+f'_p{a.frames}'
    dest=a.work.resolve()/label;dest.mkdir(parents=True,exist_ok=True);ok=dest/'ok.json'
    expected=dict(sequence=sig['sequence'],qp=sig['qp'],start=sig['start'],frames=a.frames,native_horizon=sig['frames'],
        prefix_stream_sha=hashlib.sha256(raw[:cut]).hexdigest(),native_log_prefix_sha=hashlib.sha256(original).hexdigest())
    if ok.exists():
        m=json.loads(ok.read_text())
        if m['identity']!=expected or any(sha(dest/m['attempt']/k)!=v for k,v in m['files'].items()):raise ValueError('existing captured prefix differs')
        return label
    sub=Path(tempfile.mkdtemp(dir=dest,prefix='attempt_'))
    (sub/'stream.bin').write_bytes(raw[:cut]);(sub/'encode.log').write_bytes(original);md,rd=check_log(sub/'encode.log',a.frames,False,False)
    with (sub/'decode.log').open('xb') as fp:
        subprocess.run([str(decoder),'-b',str(sub/'stream.bin')],stdout=fp,stderr=subprocess.STDOUT,check=True,timeout=a.frames*10)
    if check_log(sub/'decode.log',a.frames,True,False)[0]!=md:raise ValueError('independent official prefix reconstruction mismatch')
    witness=sub/'closed.txt';witness.write_text(f'{a.frames} {lead} {cut} {n_tokens}\n'+''.join(f'{h} {n}\n' for h,n in tokens[:n_tokens+4]))
    proof=subprocess.check_output(['lake','env','lean','--run','CheckClosedPrefix.lean',str(witness)],cwd=ROOT/'lean',text=True).strip()
    files={k:sha(sub/k) for k in ('stream.bin','encode.log','decode.log','closed.txt')};sync_files(sub/k for k in files)
    m=dict(identity=expected,kind=prov['kind'],provenance=prov,attempt=sub.name,files=files,official_decoder=sha(decoder),
        original_observed_size=len(raw),closed_picture_suffixes_seen=len(images),closed_prefix_bytes=cut,native_picture_bits=sum(int(r[0]) for r in rd.values()),lean=proof)
    file=sub/'receipt.json';publish(file,json.dumps(m,indent=2)+'\n');os.link(file,ok);sync_directory(dest)
    return label


def measure(a,label):
    dest=a.work.resolve()/label;m=json.loads((dest/'ok.json').read_text());sub=dest/m['attempt'];sig=m['identity'];frames=sig['frames']
    if any(sha(sub/k)!=v for k,v in m['files'].items()):raise ValueError('prefix is not the verified original output')
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    fixed=ROOT/'docs/experiments/results';env_tables=[]
    for t,variable in [('r61_temporal','HHI_R61_TABLE'),('r62_zero','HHI_R62_TABLE')]:
        dr=fixed/t/'development';table=dr/'table.txt'
        if sha(table)!=json.loads((dr/'frozen.json').read_text())['table']:raise ValueError('different temporal codebook')
        os.environ[variable]=str(table);env_tables.append(sha(table))
    if frames>96 and not a.compact:raise ValueError('original multi-arm diagnostic has a 96-picture observation capacity')
    work=a.work.resolve()/(f'wire_{a.version}_compact' if a.compact else f'wire_{a.version}')
    work.mkdir(exist_ok=True)
    mirror=(a.compact.resolve() if a.compact else ROOT/f'runs/ts_r{a.version}/wire/DecoderApp');receiver=ROOT/f'runs/ts_r{a.version}/native_v1/DecoderApp'
    if not mirror.exists():raise ValueError('missing verified arithmetic bridge')
    policies=(0,28) if a.compact else (0,4,8,12,16,20,24,28)
    rows=run_case(work,out,dest,receiver,policies=policies,profile='joint_online' if a.version==69 else 'joint_reduced',
        reference=({'signature':sig},sub),mirror=mirror,validate_masks={0,28})
    b=work/label;data=list(csv.DictReader((b/'m28_picture_bits.csv').open()));summary=[];same_substreams=0
    old=a.work.resolve()/f'wire_{a.version}'/label
    if a.compact and (old/'wire_m28.bin').is_file():
        for mask in (0,28):
            if sha(b/f'wire_m{mask}.bin')!=sha(old/f'wire_m{mask}.bin'):raise ValueError('compact path changed actual file')
            for i in range(frames):
                relative=f'segment_{i:06}_m{mask}.bin'
                if sha(b/relative)!=sha(old/relative):raise ValueError('compact path changed entropy substream')
                same_substreams+=1
    ranges=[(0,frames)]+([(start,min(frames,start+32)) for start in range(0,frames,32)] if frames>32 else [])
    for start,end in ranges:
        part=data[start:end];den=sum(int(v['anchor_bits']) for v in part);delta=sum(int(v['test_bits'])-int(v['anchor_bits']) for v in part)
        summary.append(dict(source_kind=m['kind'],sequence=sig['sequence'],qp=sig['qp'],native_start=sig['start'],native_horizon=sig['native_horizon'],
            prefix_frames=frames,first_poc=start,exclusive_end=end,actual_anchor_bits=den,wire_delta_bits=delta,
            fixed_q_J_pct=100*delta/den,independently_decoded=frames,formal_full_points=0))
    write_csv(out/'spans.csv',summary);write_csv(out/'wire.csv',rows)
    sync_files([b/'wire_m0.bin',b/'wire_m28.bin',b/'m28.decode.log',b/'m28_picture_bits.csv'])
    temporary=[]
    if a.compact and frames>96 and not a.keep_segments:
        for i in range(frames):
            for mask in (0,28):
                f=b/f'segment_{i:06}_m{mask}.bin';temporary.append((f,dict(poc=i,mask=mask,bytes=f.stat().st_size,sha256=sha(f))))
        write_csv(out/'substream_hashes.csv',[v for _,v in temporary])
    publish(out/'identity.json',json.dumps(dict(capture=sha(dest/'ok.json'),mirror=sha(mirror),normal_decoder=sha(receiver),model_tables=env_tables,matched_earlier_substreams=same_substreams,
        active_stream=sha(b/'wire_m28.bin'),original=sha(sub/'stream.bin'),formal_full_points=0),indent=2)+'\n')
    for f,_ in temporary:f.unlink()
    if a.compare:
        control,ref=read_arm(folder(a.compare),'reference')
        same=sha(ref/'stream.bin')==sha(sub/'stream.bin')
        equal=check_log(ref/'encode.log',control['signature']['frames'],False,False)==check_log(sub/'encode.log',frames,False,False)
        publish(out/'independent_prefix.json',json.dumps(dict(comparison=a.compare,pictures_and_native_RD_identical=equal,
            same_complete_native_bytes=same,separate_reference=sha(ref/'stream.bin'),continuous_source=sha(sub/'stream.bin')),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--window',help='registered independent 32/64-picture reference instead of a formal job')
    p.add_argument('--interrupted-stage',type=Path,help='recover only hash-closed pictures from an identified prior-boot formal stage')
    p.add_argument('--observation',type=Path,help='saved live process observation when the prior stage predates boot-ID registration')
    p.add_argument('--from-capture',help='reuse a previously signed original snapshot after the encoder exits')
    p.add_argument('--name');p.add_argument('--qp',type=int);p.add_argument('--frames',type=int);p.add_argument('--version',type=int,choices=(69,72),default=69)
    p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r76');p.add_argument('--root',type=Path,default=ROOT/'runs/ts_r69_full_validation')
    p.add_argument('--keep-segments',action='store_true',help='keep temporary substreams even for long compact captures')
    p.add_argument('--compare');p.add_argument('--compact',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.interrupted_stage and (a.window or a.from_capture) or a.observation and not a.interrupted_stage:
        p.error('archival source and observation must identify one formal stage')
    if a.from_capture:
        if Path(a.from_capture).name!=a.from_capture:raise ValueError('invalid capture name')
        measure(a,a.from_capture);return
    if not a.window and (not a.name or a.qp not in (22,27,32,37)):raise ValueError('provide a registered full point or sealed window')
    if not a.frames or a.frames<1:raise ValueError('requested prefix must contain pictures')
    try:label=capture(a)
    except NotYet as e:print(str(e),flush=True);raise SystemExit(3)
    measure(a,label)


if __name__=='__main__':main()
