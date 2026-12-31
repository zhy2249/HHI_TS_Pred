"""Same-link implementation screen; all candidate programs decode the original S13-22 stream."""
from clocks import *
from combine import inventory
import clocks,fcntl
def measure():
    keys=['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37']
    inp={k:(s,n,p)for s,k,n,p in inventory()if k in keys}
    assert len(inp)==4
    clocks.bycase=lambda:inp
    prof=dict(roster)
    archive=r/'versions/S13R1'
    prof.update({'S8-12':('s8_fused_hi',r/'versions/S8',12),'S13-22':('s13_high',archive,22)})
    out=r/'products13'
    rec=rows(out/'proofs.csv')
    for mode in ('ref','product'):
        v=[x for x in rec if x['layout']==mode and x['case']in keys and int(x['profile'])==22]
        assert len(v)==4 and all(x['input']==sha(r/'s13_high'/x['case']/'stream.bin')and int(x['checked'])==32 for x in v)
        prof[mode]=('s13_high',out/mode,22)
    stage='product13'
    path=r/'clocks'/stage
    if (path/'means.csv').is_file():return
    if path.exists():path.rename(path.with_name(stage+'_partial_'+str(time.time_ns())))
    clocks.clocks(stage,keys,prof,6)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        measure()
