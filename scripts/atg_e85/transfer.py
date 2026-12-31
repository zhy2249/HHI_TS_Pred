"""Read two archived, spatially disjoint temporal windows. No new encoding."""
from pathlib import Path
import sys,subprocess,json,shutil,hashlib
from remux import run,sha
from streams import read
from ledger import dump,summary
import rates
r,prior,decoder=map(Path,sys.argv[1:])
t=Path(__file__).resolve().parent
tags=[];meta=[]
for name,start,fps in [('BasketballDrill',384,50),('Johnny',352,60)]:
 for q in (22,27,32,37):
    key=f'LB_{name}_s{start}_f32_q{q}'
    a=prior/'ce'/key/'d0'
    b=r/'data'/key;b.mkdir(exist_ok=True,parents=True)
    track=json.loads((a/'result.json').read_text())
    v=track['run']
    assert v==json.loads((a/'run.json').read_text()) and v['case']==['LB',name,start,32,q] and v['depth']==0
    assert v['cfg']==sha(Path('cfg/encoder_lowdelay_nx2High.cfg').read_bytes())
    cfg=Path('cfg/per-sequence/'+name+'.cfg').read_bytes().replace(b'\r\n',b'\n')
    assert v['sequence'] in (sha(cfg),sha(cfg.replace(b'\n',b'\r\n')))
    for k,f in [('stream','stream.bin'),('log','encode.log')]:assert sha((a/f).read_bytes())==track[k],key
    out=b/'input.bin'
    shutil.copyfile(a/'encode.log',b/'encode.log')
    shutil.copyfile(a/'stream.bin',out)
    poc,_,_=summary(b/'encode.log',32,out.read_bytes(),fps)
    if not (b/'ready.json').exists():
        md=read(r/'probe/observer',out,b,32)
        assert md==[v[-1] for v in poc]
        (b/'ready.json').write_text(json.dumps(dict(hash=sha(out.read_bytes()),md5=md),indent=2)+'\n')
    assert json.loads((b/'ready.json').read_text())['md5']==[v[-1]for v in poc]
    meta.append(dict(case=key,cfg=v['cfg'],source='E4/ce/'+key+'/d0',seq=v['sequence'],input_sha=track['stream'],log_sha=track['log']))
    tags.append('transfer '+key+' 32\n')
    print(key,'read ok',flush=True)
(r/'transfer.txt').write_text(''.join(tags))
dump(r/'results/transfer_inputs.csv',meta)
for folder,profiles in [('ref',[(0,'current'),(1,'e41'),(3,'e82'),(5,'f')]),('cp',[(7,'E85-B'),(8,'E85-H')])]:
    stage=folder+'-transfer'
    spec='refs.spec' if folder=='ref' else 'release.spec'
    subprocess.run([str(r/'price'),str(r),'transfer',stage,str(r/spec)],check=True)
    run(r,'transfer',stage,profiles,decoder)
rates.report(r,'cp',r/'results','transfer')
print('Transfer verified.')
