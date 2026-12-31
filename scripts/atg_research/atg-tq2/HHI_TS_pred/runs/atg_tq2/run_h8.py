from common import *
import concurrent.futures
pack=R/'H8/HHI'
app=pack/'bin/release'
paths=R/'pack_test'
def test(k,typ):
    base,receipt=area(k)
    stream={'Current':base/'input.bin','H8':R/'h8'/k/'15/stream.bin','unknown':R/'shared'/k/'127/stream.bin'}[typ]
    path=paths/k;path.mkdir(exist_ok=True,parents=True)
    d=app/'DecoderApp'
    proc=subprocess.run([d,'-b',stream],cwd=path,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    txt=proc.stdout.decode(errors='replace')
    (path/(typ+'.log')).write_text(txt)
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',txt)
    if typ=='unknown':ok=proc.returncode!=0 and 'unknown TQ2 profile' in txt
    else:ok=proc.returncode==0 and md==receipt['md5'] and len(md)==int(cat[k]['frames']) and ('TQ2-H8 decoder SPS D398' in txt)==(typ=='H8')
    assert ok,(k,typ,txt[-630:])
    return dict(case=k,mode=typ,md5=len(md),expected=len(receipt['md5']),exit=proc.returncode,ok=ok,program=sha(d),hash=sha(stream))
if __name__=='__main__':
    ks=jsonfile(R/'u32.json')['native']
    checks=[test(ks[0],t)for t in ['Current','unknown','H8']]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:checks+=list(pool.map(lambda k:test(k,'H8'),ks[1:]))
    save(R/'pack.csv',checks)
    print('H8 checked',len(checks),flush=True)
