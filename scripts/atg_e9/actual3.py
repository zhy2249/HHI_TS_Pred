"""Evaluate only the frozen candidates on hold-out locations and the external B window."""
from combine import *
import time,shutil
versions=[('s3_synth',8),('s3_rich',9)]
exe=r/'versions/S3'
def verify():
    lock=json.loads((r/'freeze3.json').read_text())
    for loc,h in lock['hashes'].items():
        # The working encoder may already be a later profile. Check the exact frozen source.
        path=exe/'HHI'/loc if loc.startswith('source/')else w/loc
        assert sha(path)==h,loc
    check=exe/'HHI/E9-SHA256SUMS'
    assert sha(check)=='03ddebae7bac656a0ec89037f5f4a09dac3fdaea1984007097b330a14a61b382'
    for line in check.read_text().splitlines():
        h,k=line.split('  ',1)
        assert sha(exe/'HHI'/k)==h
def panels(tag):
    verify();load()
    scopes=['main','classB','history','dev32','unseen32','market']if tag=='bound3'else ['freshB']
    for scope in scopes:
        items=[(k,n) for sc,k,n,p in inventory() if sc==scope]
        assert items
        if not all((r/name/k/f'{i}.rbsp').exists() and (r/name/k/f'{i}.rbsp').stat().st_size>0 for name,v in versions for k,n in items for i in range(n)):
            subprocess.run([r/'mix3',r,scope,'s3'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
            subprocess.run(['sync','-f',r],check=True)
    specs=[('s2_med','s2_med',0xe916),('s2_high','s2_high',0xe915)]+[(nm,nm,0xe910+v)for nm,v in versions]
    price9.rates9(specs,r/tag,scopes,True,'s2_med')
    subprocess.run(['sync','-f',r],check=True)
    print(time.ctime(),'prepared',tag,flush=True)
def gates():
    s=(t/'gates2.py').read_text().replace("versions/S2","versions/S3").replace("({},17)","({},19)").replace("range(8)","range(10)").replace("('8','9',''","('10','11',''").replace("compiled=6 revision=S2","compiled=8 revision=S3").replace("'s2_lite'))","'s2_lite','s3_synth','s3_rich'))").replace("'S2'","'S3'")
    s=s.replace("            for app,k,env,ok in options:", "            if mode>=19:options.append((r/'versions/S2/DecoderApp','S2',{},False))\n            for app,k,env,ok in options:")
    s=s.replace("gates2.csv","gates3.csv")
    (t/'gates3.py').write_text(s)
    subprocess.run([sys.executable,t/'gates3.py'],check=True)
    a=rows(r/'gates3.csv')
    assert len(a)==84 and any(x['version']=='S3' and x['app']=='DecoderApp'and x['mode']=='20' and x['frames']=='3'for x in a)
def run(tag):
    verify();load()
    labels=rows(r/tag/'bits.csv')
    tags=list(dict.fromkeys(v['scope']for v in labels))
    for key,v in versions:
        check_native.batch(key,exe/'DecoderApp',v,tags)
        pts={x['case']:x for x in labels if x['name']==key}
        z=rows(r/key/'decoded.csv')
        assert len(z)==len(pts)
        for x in z:
            assert x['input']==pts[x['case']]['sha256'] and x['output']==x['cur_sha']
        save(r/tag/(key+'_verified.csv'),z)
        print('checked',key,len(z),sum(int(y['frames'])for y in z),flush=True)
    if tag=='bound3':gates()
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    command,tag=sys.argv[1:];assert tag in ('bound3','btest3')
    if command=='prepare':panels(tag)
    if command=='validate':run(tag)
    print(time.ctime(),command,'ok',flush=True)
