from actual10 import *
def decode10check(tag):
    verify();load()
    identity=app_info('S10')
    reference='bound3'if tag=='bound10'else 'btest3'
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
