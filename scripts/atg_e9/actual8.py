"""Only frozen S8 profiles get native identities. Active snapshots are kept separate."""
from combine import *
from common_report import app_info
import time,land5,land6,tempfile
versions=[('s8_joint','u8_joint',10),('s8_fused','u8_fused',11),('s8_fused_hi','u8_fused_hi',12),('s8_leaf','tree_leaf',13)]
exe=r/'versions/S8'
def verify():
    lock=json.loads((r/'freeze8.json').read_text())
    for loc,h in lock['hashes'].items():assert sha(w/loc)==h,loc
    f=exe/'HHI/E9-SHA256SUMS'
    assert sha(f)=='b9886891f35e4f71b0f665e247f5c52800902b4659996bd0b7b87893fe1a0cbb'
    for line in f.read_text().splitlines():
        h,k=line.split('  ',1)
        assert sha(exe/'HHI'/k)==h
def scopes(tag):return ['main','classB','history','dev32','market','unseen32']if tag=='bound8'else ['freshB']
def prepare(tag):
    verify();load()
    for sc in scopes(tag):
        items=[(s,k,n,p)for s,k,n,p in inventory()if s==sc]
        assert items
        if sc in ('market','unseen32','freshB'):
            for tool in (land5,land6):
                with futures.ThreadPoolExecutor(2)as group:list(group.map(tool.run,items))
                subprocess.run(['sync','-f',r],check=True)
            for prog,prefix,key in [('leaf6','tree','leaf'),('union8run','u8','fused_hi')]:
                if not all((r/(prefix+'_'+key)/k/f'{i}.rbsp').is_file()and (r/(prefix+'_'+key)/k/f'{i}.rbsp').stat().st_size>0 for _,k,n,p in items for i in range(n)):
                    subprocess.run([r/prog,r,sc,prefix],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
                    subprocess.run(['sync','-f',r],check=True)
        for _,k,n,p in items:
            for name,loc,v in versions:
                dest=r/name/k;dest.mkdir(exist_ok=True,parents=True)
                for i in range(n):
                    srcfile=r/loc/k/f'{i}.rbsp'
                    destfile=dest/srcfile.name
                    if not destfile.is_file():os.link(srcfile,destfile)
                    assert sha(destfile)==sha(srcfile) and destfile.stat().st_size
    controls=[('s2_med','s2_med',0xe916),('s3_synth','s3_synth',0xe918),('s3_rich','s3_rich',0xe919)]
    price9.rates9(controls+[(z,z,0xe910+v)for z,k,v in versions],r/tag,scopes(tag),True,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
def gates():
    s=(t/'gates3.py').read_text().replace('versions/S3','versions/S8').replace('({},19)','({},21)').replace('range(10)','range(14)').replace("('10','11',''","('14','99','100','1x',''").replace('compiled=8 revision=S3','compiled=10 revision=S8').replace("'s3_rich'))","'s3_rich','s8_joint','s8_fused','s8_fused_hi','s8_leaf'))").replace("'S3'","'S8'")
    s=s.replace('            for app,k,env,ok in options:',"            if mode>=21:options.append((r/'versions/S3/DecoderApp','S3',{},False))\n            for app,k,env,ok in options:")
    s=s.replace("gates3.csv","gates8.csv")
    (t/'gates8.py').write_text(s)
    subprocess.run([sys.executable,t/'gates8.py'],check=True)
    a=rows(r/'gates8.csv')
    assert len(a)==118 and any(x['version']=='S8'and x['app']=='DecoderApp'and x['mode']=='24'and x['frames']=='3'for x in a),len(a)
    subprocess.run(['sync','-f',r],check=True)
def decode(tag):
    verify();load()
    identity=app_info('S8')
    reference='bound3'if tag=='bound8'else 'btest3'
    checks={x['case']:x for x in rows(r/reference/'s3_synth_verified.csv')}
    inputs={(x['case'],x['name']):x for x in rows(r/tag/'bits.csv')}
    control={(x['case'],x['name']):x for x in rows(r/reference/'bits.csv')}
    original=sha(src/'DecoderApp')
    def verify_point(task):
        sc,k,n,p,name,v=task
        rec=checks[k]
        assert rec['reference']==original and rec['cur_sha']==rec['output']and rec['checked']==str(n)
        assert inputs[k,'Current']['sha256']==control[k,'Current']['sha256']==sha(p/'input.bin')
        dest=r/name/k/'native'
        receipt=dest/'receipt.json'
        app=exe/'DecoderApp';bit=dest.parent/'stream.bin'
        assert sha(bit)==inputs[k,name]['sha256']
        if receipt.exists() and receipt.stat().st_size:
            z=json.loads(receipt.read_text())
        else:
            z=check_native.decode(app,bit,dest,k,n,p,v)
            assert z['output']==rec['cur_sha'],(k,name)
            z.update(reference=original,cur_sha=rec['cur_sha'])
            (dest/'rec.yuv').unlink()
            receipt.write_text(json.dumps(z,indent=2))
            with receipt.open('rb')as fp:os.fsync(fp.fileno())
            print(time.asctime(),k,v,n,flush=True)
        assert z['output']==z['cur_sha']==rec['cur_sha']and z['input']==sha(bit)and z['profile']==v and z['decoder']==identity['apps']['DecoderApp'] and z['checked']==n
        return z
    points=sorted([x for x in inventory()if x[0]in scopes(tag)],key=lambda y:(y[2],-int(y[1].split('_q')[-1])))
    assert len(points)==len(checks)
    for name,loc,v in versions:
        with futures.ThreadPoolExecutor(2)as pool:proof=list(pool.map(verify_point,[(*x,name,v)for x in points]))
        save(r/tag/(name+'_verified.csv'),proof)
        print('validated',name,len(proof),sum(x['frames']for x in proof),flush=True)
        subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    option,tag=sys.argv[1:]
    assert tag in ('bound8','btest8')
    if option=='prepare':prepare(tag)
    elif option=='gates':gates()
    elif option=='decode':decode(tag)
    else:raise ValueError(option)
    print('complete',option,tag,flush=True)
