from clocks import *
from combine import inventory
import clocks,fcntl
def run(group):
    assert os.sched_getaffinity(0)=={10}
    inputs={k:(sc,n,p)for sc,k,n,p in inventory() if sc in ('main','classB','history','unseen32','freshB')}
    clocks.bycase=lambda:inputs
    roster13=dict(roster)
    roster13.update({'S8-12':('s8_fused_hi',r/'versions/S8',12),'S10-20':('s10_pairLite',r/'versions/S10',20),
                     'S13-22':('s13_high',r/'versions/S13R1',22),'S13-24':('s13_lite',r/'versions/S13R1',24)})
    keys={'pilot13':pilot,'long13':['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37'],
          'ritual13':[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]}[group]
    root=r/'clocks'/group
    if (root/'means.csv').exists():return
    if root.exists():root.rename(root.with_name(group+'_partial_'+str(time.time_ns())))
    clocks.clocks(group,keys,roster13,len(roster13))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for k in sys.argv[1:]:run(k)
