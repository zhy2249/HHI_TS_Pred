"""Existing BQTerrace and alternate configuration only. No new encoder job."""
from combine import *
import land5,land6
from common_report import app_info
from ledger import summary
def repeat():
    target=r/'extra10'
    roster=[('S3-8','s3_synth',8),('S8-10','s8_joint',10),('S8-12','s8_fused_hi',12),('S9-14','s9_pressure',14),('S10-18','s10_pair',18),('S10-20','s10_pairLite',20)]
    recorded=rows(r/'alt/alternates.csv')
    data=[]
    for case in inventory():
        sc,k,n,p=case
        if sc not in ['bq','ra']:continue
        assert n==3
        base,=[v for v in recorded if v['case']==k and v['method']=='Current']
        cur=(p/'input.bin').read_bytes()
        assert bytedigest(cur)==base['sha256']and count(cur)==int(base['bits'])
        def run(*args):
            subprocess.run([r/args[0],r,sc,*args[1:]],check=True,env=dict(clean(),OMP_NUM_THREADS='1'))
        for name in ('s2_med','s2_high'):
            assert (r/name/k/'0.rbsp').exists()
        run('mix3','s3')
        land5.run(case);land6.run(case)
        run('leaf6','tree');run('union8run','u8')
        def point(a,b,v):
            folder=r/a/k;folder.mkdir(exist_ok=True,parents=True)
            for i in range(n):
                inp=r/b/k/f'{i}.rbsp';out=folder/inp.name
                if not out.exists():os.link(inp,out)
                assert sha(inp)==sha(out)
        for a,b,v in [('s8_joint','u8_joint',10),('s8_fused_hi','u8_fused_hi',12)]:point(a,b,v)
        run('rates9c','cost9');run('node9','node9')
        for a,b,v in [('s9_pressure','node9_pressure',14),('s9_adaptive','node9_adaptive',16)]:point(a,b,v)
        run('price10','fee10');run('price10b','tap10')
        for a,b,v in [('s10_pair','tap10_pair',18),('s10_pairLite','tap10_pairLite',20)]:point(a,b,v)
        comparison=[]
        for a,b,v in [('Current','',0),('E85-M','rows',-1)]+roster:
            exe=src if not v else m if v==-1 else r/'versions'/a.split('-')[0]
            raw=cur if not v else signal(rewrite(cur,p,r/b/k,n)[0],0xe855 if v==-1 else 0xe910+v)
            path=target/k/a;path.mkdir(parents=True,exist_ok=True)
            bit=path/'stream.bin';bit.write_bytes(raw)
            state=check_native.decode(exe/'DecoderApp',bit,path,k,n,p,v if v>0 else -1)
            assert state['output']==base['rec']and state['checked']==3
            if v==-1:assert 'ATG E8.5 SPS profile=5'in (path/'decoder.log').read_text()
            if v<=0:
                original='Current'if not v else 'M'
                row,=[x for x in recorded if x['case']==k and x['method']==original]
                assert state['input']==row['sha256']
            bits=count(raw)
            comparison.append(dict(scope=sc,case=k,method=a,qp=37,frames=3,bits=bits,file_bits=8*len(raw),rate_kbps=bits*60/3000.,current_bits=count(cur),current_rate_kbps=count(cur)*60/3000.,pct_current=100*(bits/count(cur)-1),
                               sha256=state['input'],output=state['output'],checked=state['checked'],decoder=state['decoder'],**{x:base[x]for x in ['psnr_y_db','psnr_u_db','psnr_v_db']}))
            print(sc,a,bits,flush=True)
            (path/'rec.yuv').unlink()
        for x in comparison:x['pct_m']=100*(x['bits']/comparison[1]['bits']-1)
        data.extend(comparison)
        subprocess.run(['sync','-f',r],check=True)
    assert len(data)==16
    save(target/'comparison.csv',data)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':repeat()
