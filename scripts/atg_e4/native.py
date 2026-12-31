"""Paired native HHI trials. Keep each stdout, independent audit and decoded YUV."""
import argparse
from pathlib import Path
import subprocess
import os
import json
from archive import ROOT,sha

def trial(case,mode,binary,out,video,trialname=None,audit=True):
    cfg,seq,skip,n,q=case
    name=f'{cfg}_{seq}_s{skip}_f{n}_q{q}'
    dest=out/name/(trialname or f'd{mode}')
    dest.mkdir(parents=True,exist_ok=True)
    seqcfg=ROOT/'cfg/per-sequence'/f'{seq}.cfg'
    f=next(x.split(':')[1].strip().split()[0] for x in seqcfg.read_text().splitlines() if x.startswith('InputFile'))
    matches=list(video.glob('*/'+f))
    if len(matches)!=1:raise ValueError(matches)
    cfgfile=ROOT/('cfg/encoder_'+{'LB':'lowdelay','RA':'randomaccess'}[cfg]+'_nx2High.cfg')
    inp=matches[0]
    enc,dec=(binary/s for s in ['EncoderApp','DecoderApp'])
    stream=dest/'stream.bin'
    log=dest/'encode.log'
    command=[enc,'-c',cfgfile,'-c',seqcfg,'-i',inp,'-fs',str(skip),'-f',str(n),'-q',str(q),'-b',stream,
             '--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o','']
    info=dict(case=case,depth=mode,encoder=sha(enc),decoder=sha(dec),cfg=sha(cfgfile),sequence=sha(seqcfg),
              audit=audit,command=[str(s) for s in command])
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','GEOM_','HHI_ATG_'))}
    env.update(HHI_ATG_E4_AUDIT=str(int(audit)),HHI_ATG_E4=str(mode))
    marker=dest/'result.json'
    if marker.exists():
        old=json.loads(marker.read_text())
        if old['run']==json.loads(json.dumps(info)) and old['stream']==sha(stream) and old['decode']==sha(dest/'decode.yuv'):
            print('reuse',dest,flush=True)
            return
        raise ValueError(f'identity changed, use a new destination for {dest}')
    print('begin',dest,flush=True)
    run=dest/'run.json'
    images=list(dest.glob("ckpt_EncoderApp_*.dmtcp"))
    if images and (len(images)!=1 or json.loads(run.read_text())!=info):raise ValueError('snapshot identity')
    if not images:
        run.write_text(json.dumps(info,indent=2)+'\n')
        with run.open('rb') as f:os.fsync(f.fileno())
    if 'E4_NATIVE_CKPT' in env:
        tools=Path(env['E4_NATIVE_CKPT']).resolve()
        env={k:env[k] for k in ('HOME','USER','HHI_ATG_E4','HHI_ATG_E4_AUDIT')}
        env.update(PATH='/usr/bin:/bin',LANG='C',DMTCP_GZIP='1')
        opts=['--new-coordinator','--ckptdir',dest,'--interval',os.environ.get('E4_INTERVAL','150')]
        if images:
            cmd=[tools/'dmtcp_restart',*opts,images[0]]
        else:
            cmd=[tools/'dmtcp_launch',*opts,'--gzip','/bin/bash','-c',
                 'log=$1; audit=$2; shift 2; exec "$@" > "$log" 2> "$audit"','trial',log,dest/'audit.log',*command]
        with (dest/'process.log').open('a') as f:
            if os.getenv('E4_QUEUE_LOCK'):
                from snapshot import guarded
                guarded(cmd,env,dest,ROOT,tools,f)
            else:
                subprocess.run(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
    else:
        with log.open('w') as f,(dest/'audit.log').open('w') as a:
            subprocess.run(command,cwd=ROOT,env=env,stdout=f,stderr=a,check=True)
    txt=log.read_text()
    if not all(x in txt for x in ('SignPred:4','TS_FIXED_PREDICTOR=current','Total Time:')) or txt.count('[MD5:')!=n:
        raise ValueError(log)
    env.pop('HHI_ATG_E4')
    with (dest/'decode.log').open('w') as f:
        subprocess.run([dec,'-b',stream,'-o',dest/'decode.yuv'],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
    if (dest/'decode.log').read_text().count('(OK)')!=n:raise ValueError('decode')
    result=dict(run=info,stream=sha(stream),decode=sha(dest/'decode.yuv'),log=sha(log),audit=sha(dest/'audit.log'))
    if 'E4_NATIVE_CKPT' in os.environ:
        subprocess.run(['sync','-f',dest],check=True)
    tmp=marker.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,indent=2)+'\n')
    with tmp.open('rb') as f:os.fsync(f.fileno())
    tmp.replace(marker)
    if 'E4_NATIVE_CKPT' in os.environ:
        subprocess.run(['sync','-f',dest],check=True)
    print('done',name,mode,result['stream'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--bin',type=Path,default=ROOT/'build/atg_e4-on/bin')
    p.add_argument('--out',type=Path,default=ROOT/'runs/atg_e4_20261214/native')
    p.add_argument('--video',type=Path,default=Path.home()/'videos')
    p.add_argument('--mode',type=int,nargs='+',default=[0,4])
    p.add_argument('--cfg',choices=['LB','RA'],default='LB')
    p.add_argument('--seq',default='BasketballPass')
    p.add_argument('--skip',type=int,default=96)
    p.add_argument('--frames',type=int,default=32)
    p.add_argument('--qp',type=int,nargs='+',default=[27])
    a=p.parse_args()
    for q in a.qp:
        for m in a.mode:
            trial([a.cfg,a.seq,a.skip,a.frames,q],m,a.bin.resolve(),a.out.resolve(),a.video.resolve())
