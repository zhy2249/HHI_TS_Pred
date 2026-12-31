"""F2 identity and word-level reproduction. All public decoder optimizations are absent."""
import sys,subprocess,json,os,csv,tempfile,re
from pathlib import Path
from measure import clean,save,decode,digest,sources

def verify(base,dest,fast,old,off,analyser,cold,roundtrip,source):
    cases=sources(base,'all')
    sample=next(x for x in cases if x['scope']=='main' and x['title']=='RaceHorsesC' and x['qp']==37)
    rows=[]
    with tempfile.TemporaryDirectory() as tw:
        dst=Path(tw)/'check.yuv'
        def run(tag,exe,expect,mask=None,simd=None):
            if dst.exists():dst.unlink()
            meta=decode(base,sample,5,exe,expect,mask,dst,simd)
            assert digest(dst)==sample['rec']
            rows.append(dict(test=tag,mode=mask,simd=simd or 'AVX2',exit=0,md5=meta['md5'],exe=digest(exe),rec=sample['rec']))
        run('J1',old,'j1')
        run('F2',fast,'f2')
        run('F2-request',fast,'f2',1)
        run('F2-rollback',fast,'f2',0)
        run('F2-compiled-off',off,'disabled')
        run('F2-analyser',analyser,'diag')
        run('F2-standalone',cold,'f2')
        run('F2-SSE41',fast,'f2',1,'SSE41')
        run('F2-AVX',fast,'f2',1,'AVX')
        fp=base/sample['case']/'v5.bin'
        for tag,exe,values in [('normal',fast,['','01','x','2','-1',' 1']),('compiled-off',off,['1']),('analyser',analyser,['1']),('no-S2',fast,['1'])]:
            for v in values:
                env=dict(clean(),HHI_ATG_E84=v)
                if tag=='no-S2':env['HHI_ATG_E82']='0'
                z=subprocess.run([str(exe),'-b',str(fp)],env=env,capture_output=True)
                assert z.returncode==2 and b'Invalid or unavailable HHI_ATG_E84' in z.stderr
                rows.append(dict(test=tag+'-reject',mode=repr(v),simd='',exit=2,md5='',exe=digest(exe),rec=''))
        for d in [roundtrip]:
            runfile=d/sample['case']/'v5'
            job=json.loads((runfile/'run.json').read_text())
            assert (runfile/'stream.bin').read_bytes()==fp.read_bytes()
            assert job['stream']==digest(fp)==sample['5'] and digest(runfile/'rec.yuv')==sample['rec']==job['rec']
            assert job['job']['mode']==5 and job['job']['n']==3 and job['job']['qp']==37
            assert digest(source)==job['job']['sha']
            assert 'SignPred:4' in (runfile/'encode.log').read_text()
            save(dest/'encoder.csv',[dict(case=sample['case'],profile=5,frames=3,bytes=fp.stat().st_size,original_sha=digest(fp),
                    encoder=job['job']['sha'],candidate_sha=job['stream'],rec_sha=job['rec'],status='bytes_and_rec_match')])
    save(dest/'gates.csv',rows)
    print(len(rows),'tests and byte-exact encoder output')
if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
