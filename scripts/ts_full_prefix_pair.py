#!/usr/bin/env python3
"""Compare a normal full candidate at a closed boundary with its independent reference and entropy replay."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_full_live import actual_processes
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r76_prefix import boundary,native_log_prefix,read_visible,NotYet


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',required=True);p.add_argument('--qp',type=int,required=True);p.add_argument('--frames',type=int,required=True)
    p.add_argument('--root',type=Path,default=ROOT/'runs/ts_r69_full_validation')
    p.add_argument('--captures',type=Path,default=ROOT/'runs/ts_r76')
    p.add_argument('--work',type=Path,default=ROOT/'runs/ts_full_prefix_pairs');p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();n=a.frames;plan=json.loads((root/'plan.json').read_text())
    key=(a.name,a.qp,'candidate');job=next(j for j in plan['planned_commands'] if (j['name'],j['qp'],j['role'])==key)
    label=f'full_{a.name}_q{a.qp}_p{n}';origin=a.captures.resolve()/label;reference=json.loads((origin/'ok.json').read_text())
    if reference['kind']!='prefix_of_full_normal_reference' or reference['provenance']['plan']!=sha(root/'plan.json') or reference['identity']['frames']!=n:
        raise ValueError('different independently signed full reference prefix')
    basis=origin/reference['attempt'];replay=None
    for sub in ('wire_69_compact','wire_69'):
        path=a.captures.resolve()/sub/label/'wire_m28.bin'
        if path.is_file():
            if replay and sha(path)!=sha(replay):raise ValueError('equivalent mirrors disagree')
            replay=path
    if not replay or any(sha(basis/k)!=v for k,v in reference['files'].items()):
        raise ValueError('missing native anchor or actual signed arithmetic payload')
    prior=a.out.resolve()/'pair.json'
    if prior.is_file():
        m=json.loads(prior.read_text());prev=Path(m['raw_outputs'])
        if (m['plan']!=sha(root/'plan.json') or m['anchor_capture']!=sha(origin/'ok.json') or
                m['mirror_stream']!=sha(replay) or m['normal_stream']!=sha(prev/'candidate.bin') or
                check_log(prev/'decode.log',n,True,True)[0]!=check_log(basis/'encode.log',n,False,False)[0]):
            raise ValueError('existing normal pair changed')
        return
    dest=root/a.name/f'qp{a.qp}'/'candidate';done=list(dest.glob('attempt_*/encode_done.json'))
    if len(done)==1:
        record=json.loads(done[0].read_text());step=done[0].parent;stream=step/record['stream'];log=step/record['log'];closed=True
        if any(sha(step/k)!=v for k,v in record['files'].items()):raise ValueError('sealed candidate changed')
        evidence=dict(encode_receipt=sha(done[0]))
    else:
        live=actual_processes(root,plan).get(key)
        if not live or live['stage']!='encode':
            raise NotYet('no live or signed full candidate encoder')
        stream=Path(live['stream']);log=stream.parent/'encode.log';closed=False
        stage=json.loads((stream.parent/'plan.json').read_text());cmd=list(job['encode']);cmd[cmd.index('-b')+1]=str(stream)
        if (stage['command']!=cmd or stage['environment']!=job['tool_environment'] or stage['cwd']!=job['cwd'] or
                live['source_binary']!=plan['programs']['candidate']['EncoderApp']):
            raise ValueError('live candidate differs from formal plan')
        evidence=dict(stage_plan=sha(stream.parent/'plan.json'),observed_pid=live['pid'],boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    data=read_visible(stream);_,_,images=boundary(data,closed)
    if len(images)<n:raise NotYet(f'candidate currently has {len(images)} closed pictures / {n}')
    log_prefix,digests=native_log_prefix(read_visible(log),n)
    if digests!=[v[1] for v in images[:n]]:raise ValueError('candidate bitstream and encoder reconstruction differ')
    raw=data[:images[n-1][0]]
    work=a.work.resolve()/label;work.mkdir(parents=True,exist_ok=True);sub=Path(tempfile.mkdtemp(prefix='pair_',dir=work))
    f=sub/'candidate.bin';f.write_bytes(raw);elog=sub/'encode.log';elog.write_bytes(log_prefix)
    decoder=Path(job['decode'][0])
    if sha(decoder)!=plan['programs']['candidate']['DecoderApp']:raise ValueError('wrong independent candidate receiver')
    dlog=sub/'decode.log'
    with dlog.open('xb') as out:
        subprocess.run([str(decoder),'-b',str(f)],stdout=out,stderr=subprocess.STDOUT,check=True,timeout=10*n)
    md,r0=check_log(basis/'encode.log',n,False,False);candidate,r1=check_log(elog,n,False,True)
    if md!=candidate or candidate!=check_log(dlog,n,True,True)[0]:raise ValueError('candidate reconstructed a different picture')
    if sha(f)!=sha(replay):raise ValueError('normal encoder disagrees with the actual coded-picture mirror')
    rows=[]
    for i in range(n):
        old,new=r0[i],r1[i]
        if old[1:]!=new[1:]:raise ValueError('native per-component hex PSNR changed')
        rows.append(dict(poc=i,anchor_bits=int(old[0]),candidate_bits=int(new[0]),delta_bits=int(new[0])-int(old[0]),xY=old[1],xU=old[2],xV=old[3]))
    base=sum(row['anchor_bits'] for row in rows);delta=sum(row['delta_bits'] for row in rows)
    sync_files([f,elog,dlog]);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);write_csv(out/'pictures.csv',rows)
    publish(out/'pair.json',json.dumps(dict(scope='prefix of two normal full encoders, each independently decoded',frames=n,plan=sha(root/'plan.json'),
        name=a.name,qp=a.qp,anchor_capture=sha(origin/'ok.json'),candidate=evidence,candidate_decoder=sha(decoder),normal_stream=sha(f),
        mirror_stream=sha(replay),native_qualities_and_md5_identical=n,native_rate_delta_bits=delta,native_anchor_bits=base,
        native_rate_delta_pct=100*delta/base,file_delta_bits=8*(len(raw)-(basis/'stream.bin').stat().st_size),
        raw_outputs=str(sub),formal_full_points=0),indent=2)+'\n')


if __name__=='__main__':
    try:main()
    except NotYet as exc:print(str(exc),flush=True);raise SystemExit(3)
