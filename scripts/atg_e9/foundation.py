from pathlib import Path
import os,sys,subprocess,hashlib,re,csv,json,struct,concurrent.futures as futures
w=Path(__file__).resolve().parents[2];t=w/'scripts/atg_e9'
main=Path('/home/zhy/HHI/HHI_TS_pred')
prev=w.parents[1]/'atg-e85-model/HHI_TS_pred'
r=w/'runs/atg_e9_20261217'
result=r/'base'
r8=prev/'runs/atg_e85_20261216';b8=prev/'runs/atg_e85_classb_20261216'
src=main/'build/retrained-cabac-20261211-verified/reference-bin'
cur=main/'build/retrained-cabac-20261211-verified/current/bin'
m=b8/'CP3/HHI/bin/release'
D=w/'docs/experiments/results'
sys.path[:0]=[str(w/'scripts/atg_e85'),str(w/'scripts/atg_e81'),str(w/'scripts')]
from time85 import sha,clean,save
from rates import rows,BD,curve,self_test
from streams import nal,typ,count,sha as bytedigest
def cases():
    for name in ('fit','stability','main','hold','history','transfer','extra','smoke','ra'):
        for v in (r8/(name+'.txt')).read_text().splitlines():
            _,k,n=v.split()
            yield name,k,int(n),r8/'data'/k
    for p in sorted((b8/'measure').glob('lowdelay_*f3*')):
        yield ('bq' if 'BQTerrace'in p.name else 'classB'),p.name,3,p/'data'/p.name
def bycase():
    return {k:(tag,n,p)for tag,k,n,p in cases()}
def validate():
    self_test()
    anchor=json.loads((D/'retrained_cabac_anchor_20261211.json').read_text())
    cp=json.loads((D/'atg_e85_classb_20261216/catalog.json').read_text())
    for a in ('EncoderApp','DecoderApp'):
        for k,d in [('reference',src),('current',cur)]:
            assert sha(d/a)==anchor['build']['binaries'][k][a]
        assert sha(m/a)==cp['cp3'][a]
    assert sha(main.parent/anchor['reference_archive']['archive'])==anchor['reference_archive']['sha256']
    assert sha(w/'source/Lib/CommonLib/Contexts.inl')==anchor['preprocessor']['raw_table_sha256']
    assert '#define CABAC_RETRAINED_INIT 1' in (w/'source/Lib/CommonLib/TypeDef.h').read_text()
    assert sha(r/'CP3-SHA256SUMS')==cp['build_cp3']
    result.mkdir(parents=True,exist_ok=True)
    plan=[]
    for tag,k,n,p in cases():
        blob=p/'input.bin'
        info=json.loads((p/'ready.json').read_text())
        assert sha(blob)==info['hash'] and len(info['md5'])==n
        log=b8/'native'/k/'v0/encode.log' if tag=='classB' else p/'encode.log'
        plan.append(dict(scope=tag,key=k,frames=n,bits=count(blob.read_bytes()),sha256=sha(blob),log=sha(log) if log.is_file()else ''))
    save(result/'catalog.csv',plan)
    (r/'cases.txt').write_text(''.join(f'{tag} {k} {n} {p.parent.parent}\n' for tag,k,n,p in cases()))
    for tag in dict.fromkeys(row['scope']for row in plan):
        (r/(tag+'.txt')).write_text(''.join(f'{tag} {k} {n} {p.parent.parent}\n'for name,k,n,p in cases()if tag==name))
    print('validated',len(plan),sum(x['frames']for x in plan),'frames',flush=True)
    res=rows(D/'atg_e85_classb_20261216/cp3_points.csv')
    def direct(row):
        key=row['case'];tag,n,p=bycase()[key]
        expected=json.loads((p/'ready.json').read_text())['md5']
        folder=result/key;folder.mkdir(exist_ok=True)
        def run(method,exe,bitstream):
            log=folder/(method+'.log')
            with log.open('wb') as f:
                subprocess.run([exe,'-b',bitstream],env=clean(),stdout=f,stderr=f,check=True)
            text=log.read_text()
            md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',text)
            assert md==expected and len(md)==n and 'SIMD=AVX2'in text
            if method=='M':assert 'ATG E8.1 SPS mode=11' in text and 'revision=CP3' in text
        f=b8/row['stream']
        assert sha(f)==row['sha256'] and count(f.read_bytes())==int(row['bits'])
        assert int(row['current_bits'])==count((p/'input.bin').read_bytes())
        run('original',src/'DecoderApp',p/'input.bin')
        run('M',m/'DecoderApp',f)
        return dict(case=key,scope=tag,n=n,source=sha(p/'input.bin'),M=sha(f),md5_match=n)
    with futures.ThreadPoolExecutor(4)as pool:
        a=list(pool.map(direct,[v for v in res if v['name']=='E85-M' and v['scope']in ('main','classB')]))
    assert len(a)==16
    save(result/'cross.csv',a)
    print('M and retrained reference cross-check OK',len(a))
if __name__=='__main__':validate()

