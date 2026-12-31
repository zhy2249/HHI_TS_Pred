from combine import *
from native17 import modes, versions as spec17
import time,fcntl
from common_report import app_info
from actual13r import link,alltags,primary,extra
exe=r/'versions/S17';folder=r/'results17'
versions=spec17
manifest='e79e047be1e77a5ff2d1095ea6d04f31cb2d37703ea8c121822ad20494433b20'
def verify():
    spec=json.loads((r/'freeze17.json').read_text())
    for loc,digest in spec['hashes'].items():assert sha(w/loc)==digest,loc
    assert {int(k):v for k,v in spec['profiles'].items()}==modes
    f=exe/'HHI/E9-SHA256SUMS';assert sha(f)==manifest
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1);assert sha(exe/'HHI'/k)==h and sha(w/k)==h,k
def prepare():
    verify();load()
    header=r/'states16/evidence_hold.csv'
    evidence=rows(header)
    assert all(sha(r/'states16'/x['case']/(x['frame']+'.u32'))==x['hash']for x in evidence)
    late=[(k,n)for sc,k,n,p in inventory()if sc in extra]
    if not all((r/'stop17_untouched'/k/f'{i}.rbsp').exists()and(r/'stop17_untouched'/k/f'{i}.rbsp').stat().st_size for k,n in late for i in range(n)):
        subprocess.run([r/'stopping17',r,','.join(extra)],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        subprocess.run(['sync','-f',r],check=True)
    for sc,k,n,p in inventory():
        if sc in alltags:
            for name,source,v in versions:link(k,n,name,source)
    plans=[(x,x,0xe910+v)for x,v in [('s14_merge',26),('s14_plain',28),('s14_peak',30),('s16_batch',32),('s16_expand',34),('s16_expandB',35)]]
    plans+=[(x,x,0xe910+v)for x,_,v in versions]
    price9.rates9(plans,folder,alltags,True,'s16_expandB')
    a=rows(folder/'points.csv');prev={(v['case'],v['name']):v for v in rows(r/'results16/points.csv')}
    assert len(a)==11*61
    for v in a:
        old=prev.get((v['case'],v['name']))
        if old:assert old['sha256']==v['sha256'] and old['bits']==v['bits']
    subprocess.run(['sync','-f',r],check=True)
def check():
    verify();load()
    identity=app_info('S17')
    inputs={(x['case'],x['name']):x['sha256']for x in rows(folder/'points.csv')}
    samples=sorted([z for z in inventory()if z[0]in alltags],key=lambda z:(z[2],-int(z[1].split('_q')[-1]),z[1]))
    assert len(samples)==61 and len(inputs)==671
    refs={x['case']:x['cur_sha']for x in rows(r/'results13/checks.csv')if x['algorithm']=='s13_high'}
    assert len(refs)==61
    prevsha=sha(src/'DecoderApp')
    for _,k,n,p in samples:assert sha(p/'input.bin')==inputs[k,'Current']
    def trial(task):
        (_,k,n,p),name,prof=task
        dest=folder/'native'/name/k
        rec=dest/'ok.json';stream=r/name/k/'stream.bin'
        if rec.is_file()and rec.stat().st_size:z=json.loads(rec.read_text())
        else:
            z=check_native.decode(exe/'DecoderApp',stream,dest,k,n,p,prof)
            assert z['output']==refs[k]
            z.update(algorithm=name,reference=prevsha,cur_sha=refs[k])
            (dest/'rec.yuv').unlink()
            rec.write_text(json.dumps(z,indent=2))
            with rec.open('rb')as fp:os.fsync(fp.fileno())
            print(time.asctime(),k,name,flush=True)
        assert z['checked']==n and z['profile']==prof and z['output']==refs[k]==z['cur_sha']
        assert z['input']==sha(stream)==inputs[k,name]and z['decoder']==identity['apps']['DecoderApp']
        return z
    data=[]
    with futures.ThreadPoolExecutor(3) as pool:
        for a in [z for z in samples if z[1]=='lowdelay_RaceHorsesC_s224_f3_q37']:
            for name,src0,prof in versions:trial((a,name,prof))
        print('three short streams OK',flush=True)
        for prof in [36,37,38]:
            name='s17_'+modes[prof];z=list(pool.map(trial,[(a,name,prof)for a in samples]))
            assert sum(x['checked']for x in z)==1131
            data.extend(z)
            subprocess.run(['sync','-f',r],check=True)
    assert len(data)==183
    save(folder/'checks.csv',data)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    opt=sys.argv[1];assert opt in ('prepare','check','gates')
    with (r/(opt+'17.lock')).open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if opt=='prepare':prepare()
        elif opt=='check':check()
        else:
            verify();subprocess.run([sys.executable,t/'gates17.py'],check=True)
            assert len(rows(r/'gates17.csv'))==405
            subprocess.run(['sync','-f',r],check=True)
    print('success',opt,flush=True)
