from combine import *
from emit14 import modes
import time,fcntl
from common_report import app_info
from actual13r import link,alltags,primary,extra
exe=r/'versions/S14';folder=r/'results14'
versions=[('s14_'+label,'region14_'+label,v)for v,label in modes.items()]
manifest='bd8c84bfb171d7db66a972159082b936994c9cfeb5935928d55c1793a4965856'
def verify():
    spec=json.loads((r/'freeze14.json').read_text())
    for loc,digest in spec['hashes'].items():assert sha(w/loc)==digest,loc
    assert {int(k):v for k,v in spec['profiles'].items()}==modes
    f=exe/'HHI/E9-SHA256SUMS';assert sha(f)==manifest
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1);assert sha(exe/'HHI'/k)==h and sha(w/k)==h,k
def setup():
    s=(t/'gates13.py').read_text().replace('versions/S13R1','versions/S14').replace('range(26)','range(31)').replace("('26','99'","('31','99'").replace('revision=S13R1','revision=S14').replace("'S13'","'S14'")
    s=s.replace("'s13_full'))","'s13_full','s14_merge','s14_both','s14_plain','s14_delta','s14_peak'))")
    s=s.replace('            for app,k,env,ok in options:',"            if mode>=37:options.append((r/'versions/S13R1/DecoderApp','S13R1',{},False))\n            for app,k,env,ok in options:")
    (t/'gates14.py').write_text(s.replace("gates13.csv","gates14.csv"))
    s=(t/'spot13r.py').read_text().replace('actual13r','actual14').replace('smoke13','smoke14').replace('results13','results14').replace('revision=S13R1','revision=S14')
    (t/'spot14.py').write_text(s)
    s=(t/'clock13.py').read_text().replace('13','14').replace("r/'versions/S14R1',22","r/'versions/S13R1',22").replace("r/'versions/S14R1',24","r/'versions/S13R1',24")
    i=s.index("    roster14.update");j=s.index('    keys=',i)
    s=s[:i]+'''    roster14.update({'S10-20':('s10_pairLite',r/'versions/S10',20),'S13-24':('s13_lite',r/'versions/S13R1',24),
                     'S14-26':('s14_merge',r/'versions/S14',26),'S14-28':('s14_plain',r/'versions/S14',28)})
'''+s[j:]
    (t/'clock14.py').write_text(s)
def prepare():
    verify();setup();load()
    from scale3 import compile_it
    for sc in extra:
        items=[z for z in inventory()if z[0]==sc];assert items
        if not all((r/'region14_peak'/k/f'{i}.rbsp').is_file() and (r/'region14_peak'/k/f'{i}.rbsp').stat().st_size for _,k,n,p in items for i in range(n)):
            print('extension',sc,flush=True)
            subprocess.run([r/'price14d',r,sc,'frozen'],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
            subprocess.run(['sync','-f',r],check=True)
    for sc,k,n,p in inventory():
        if sc in alltags:
            for name,source,v in versions:link(k,n,name,source)
    plans=[('s10_pairLite','s10_pairLite',0xe924),('s8_fused_hi','s8_fused_hi',0xe91c),('s13_high','s13_high',0xe926),('s13_lite','s13_lite',0xe928)]+[(x,x,0xe910+v)for x,_,v in versions]
    price9.rates9(plans,folder,alltags,True,'s10_pairLite')
    a=rows(folder/'points.csv');prev={(v['case'],v['name']):v for v in rows(r/'results13/points.csv')}
    assert len(a)==11*61,len(a)
    for v in a:
        old=prev.get((v['case'],v['name']))
        if old:assert old['sha256']==v['sha256'] and old['bits']==v['bits']
    subprocess.run(['sync','-f',r],check=True)
def check():
    verify();load()
    identity=app_info('S14')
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
        for prof in [26,28,29,27,30]:
            name='s14_'+modes[prof];z=list(pool.map(trial,[(a,name,prof)for a in samples]))
            assert sum(x['checked']for x in z)==1131
            data.extend(z)
            subprocess.run(['sync','-f',r],check=True)
    assert len(data)==305
    save(folder/'checks.csv',data)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    opt=sys.argv[1];assert opt in ('prepare','check','gates')
    with (r/(opt+'14.lock')).open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if opt=='prepare':prepare()
        elif opt=='check':check()
        else:
            verify();subprocess.run([sys.executable,t/'gates14.py'],check=True)
            assert len(rows(r/'gates14.csv'))==298
            subprocess.run(['sync','-f',r],check=True)
    print('success',opt,flush=True)
