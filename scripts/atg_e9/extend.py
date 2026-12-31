"""Whitelisted E4 LB_HIGH anchors for nontraining, fixed 32-picture tests."""
from foundation import *
from ledger import summary
from streams import read
import shutil
arc=prev.parents[1]/'atg-e4-ce/HHI_TS_pred/runs/atg_e4_20261214/ce'
ext=r/'ce'
baseNames=[('BQMall',64,60),('BasketballDrill',64,50),('Johnny',64,60)]
holdNames=[('PartyScene',320,50),('KristenAndSara',448,60)]
def work(a):
    title,start,fps,qp=a
    key=f'LB_{title}_s{start}_f32_q{qp}';source=arc/key/'d0'
    data=json.loads((source/'result.json').read_text());job=data['run']
    assert job==json.loads((source/'run.json').read_text())
    assert job['case']==['LB',title,start,32,qp] and job['depth']==0
    assert job['cfg']==sha(w/'cfg/encoder_lowdelay_nx2High.cfg')
    text=(w/f'cfg/per-sequence/{title}.cfg').read_bytes().replace(b'\r\n',b'\n')
    assert job['sequence'] in [bytedigest(text),bytedigest(text.replace(b'\n',b'\r\n'))]
    assert data['stream']==sha(source/'stream.bin') and data['log']==sha(source/'encode.log')
    folder=ext/'data'/key;folder.mkdir(exist_ok=True,parents=True)
    dst=folder/'input.bin';logs=folder/'encode.log';ok=folder/'ready.json'
    for name,out in [('stream.bin',dst),('encode.log',logs)]:
        if out.is_file()and out.stat().st_size:assert sha(out)==sha(source/name)
        else:shutil.copyfile(source/name,out)
    raw=dst.read_bytes()
    details,ps,sec=summary(logs,32,raw,fps)
    md=[x[-1]for x in details]
    observer=r8/'probe/observer'
    valid=ok.is_file()and ok.stat().st_size and all((folder/f'{j}.{s}').exists()and(folder/f'{j}.{s}').stat().st_size for s in ['ev','extra','view','s85','rbsp']for j in range(32))
    if not valid:
        assert read(observer,dst,folder,32)==md
        ok.write_text(json.dumps(dict(md5=md,hash=sha(dst),reader=sha(observer)),indent=2))
        for f in folder.iterdir():
            with f.open('rb')as stream:os.fsync(stream.fileno())
    mark=json.loads(ok.read_text())
    assert mark['md5']==md and mark['hash']==data['stream']and mark['reader']==sha(observer)
    print(key,'current observer OK',flush=True)
    return dict(key=key,n=32,qp=qp,source='E4/ce/'+key+'/d0',sha256=sha(dst),log=sha(logs),encoder=job['encoder'],cfg=job['cfg'],sequence=job['sequence'],units=count(raw),y=ps[0],u=ps[1],v=ps[2])
if __name__=='__main__':
    env=sys.argv[1]
    assert env in ('dev32','unseen32')
    line=baseNames if env=='dev32' else holdNames
    items=[(*a,q)for a in line for q in [22,27,32,37]]
    with futures.ThreadPoolExecutor(2) as pool:
        res=list(pool.map(work,items))
    save(ext/(env+'.csv'),res)
    (ext/(env+'.txt')).write_text(''.join(f"{env} {x['key']} 32 {ext}\n"for x in res))
    print(env,len(res),'checked')

