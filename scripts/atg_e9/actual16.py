from combine import *
from filter16 import p16 as modes, names16, run, run16, hold16
import time,fcntl
from common_report import app_info
from actual13r import link,alltags,primary,extra
exe=r/'versions/S16';folder=r/'results16'
versions=names16
manifest='4957745c0558893900602effc26d57dd6fbad51ca46f498a5af93750317efd7a'
def verify():
    spec=json.loads((r/'freeze16.json').read_text())
    for loc,digest in spec['hashes'].items():assert sha(w/loc)==digest,loc
    assert {int(k):v for k,v in spec['profiles'].items()}==modes
    f=exe/'HHI/E9-SHA256SUMS';assert sha(f)==manifest
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1);assert sha(exe/'HHI'/k)==h and sha(w/k)==h,k
def prepare():
    verify();load()
    header=r/'states16/evidence_hold.csv'
    if not header.is_file()or header.stat().st_size==0:run16(hold16)
    evidence=rows(header)
    assert all(sha(r/'states16'/x['case']/(x['frame']+'.u32'))==x['hash']for x in evidence)
    if not (r/'cost16_late/points.csv').exists():run(hold16,'late')
    for sc,k,n,p in inventory():
        if sc in alltags:
            for name,source,v in versions:link(k,n,name,source)
    plans=[('s14_merge','s14_merge',0xe92a),('s14_plain','s14_plain',0xe92c),('s14_peak','s14_peak',0xe92e),('s13_high','s13_high',0xe926)]+[(x,x,0xe910+v)for x,_,v in versions]
    price9.rates9(plans,folder,alltags,True,'s14_merge')
    a=rows(folder/'points.csv');prev={(v['case'],v['name']):v for v in rows(r/'results14/points.csv')}
    assert len(a)==11*61
    for v in a:
        old=prev.get((v['case'],v['name']))
        if old:assert old['sha256']==v['sha256'] and old['bits']==v['bits']
    subprocess.run(['sync','-f',r],check=True)
def check():
    verify();load()
    identity=app_info('S16')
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
        print('five short streams OK',flush=True)
        for prof in [34,35,31,33,32]:
            name='s16_'+modes[prof];z=list(pool.map(trial,[(a,name,prof)for a in samples]))
            assert sum(x['checked']for x in z)==1131
            data.extend(z)
            subprocess.run(['sync','-f',r],check=True)
    assert len(data)==305
    save(folder/'checks.csv',data)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    opt=sys.argv[1];assert opt in ('prepare','check','gates')
    with (r/(opt+'16.lock')).open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if opt=='prepare':prepare()
        elif opt=='check':check()
        else:
            verify();subprocess.run([sys.executable,t/'gates16.py'],check=True)
            assert len(rows(r/'gates16.csv'))==363
            subprocess.run(['sync','-f',r],check=True)
    print('success',opt,flush=True)
