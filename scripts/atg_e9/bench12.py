"""Compare two local decode kernels at identical input, with both a layout control and official S10."""
from fast12 import *
import clocks,fcntl
def measure():
    assert os.sched_getaffinity(0)=={10}
    inp={k:(sc,n,p)for sc,k,n,p in cases12()}
    assert len(inp)==4
    use=list(clocks.roster)
    profile=dict(clocks.roster)
    profile['S10-20']=('s10_pairLite',ref,20)
    for opt in ['0','1','2']:
        checks=rows(d/opt/'checks.csv')
        assert {x['case']for x in checks}==set(inp)
        assert all(int(x['checked'])==32 and x['decoder']==sha(d/opt/'DecoderApp')for x in checks)
        profile['F12-'+opt]=('s10_pairLite',d/opt,20)
    keys=['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37']
    clocks.bycase=lambda:inp
    root=r/'clocks/long12'
    if (root/'means.csv').exists():return
    if root.exists():root.rename(root.with_name('long12_partial_'+str(int(time.time()))))
    clocks.clocks('long12',keys,profile,len(profile))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    if sys.argv[1]=='control':
        import fast12
        fast12.implementation=lambda k:(ref/'HHI'/cpp).read_text()
        build(0);run(0)
    elif sys.argv[1]=='clock':
        import time
        with (r/'clocks/timer.lock').open('a')as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            measure()
