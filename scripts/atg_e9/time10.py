"""Fixed panel with six-way rotation, no kept partial blocks or favorable reruns."""
from clocks import *
from combine import load,inventory
import clocks,fcntl
def evaluate(group):
    assert os.sched_getaffinity(0)=={10}
    load()
    inp={k:(sc,n,p)for sc,k,n,p in inventory()if sc in ['dev32','unseen32','history','main','classB','market','freshB']}
    clocks.bycase=lambda:inp
    modes=dict(roster)
    modes.update({'S8-12':('s8_fused_hi',r/'versions/S8',12),'S9-14':('s9_pressure',r/'versions/S9',14),'S10-18':('s10_pair',r/'versions/S10',18),'S10-20':('s10_pairLite',r/'versions/S10',20)})
    keys={'pilot10':pilot,'long10':['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37'],
          'ritual10':[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]}[group]
    root=r/'clocks'/group
    if (root/'means.csv').is_file():return
    if root.exists():
        root.rename(r/'clocks'/(group+'_partial_'+str(time.time_ns())))
    clocks.clocks(group,keys,modes,len(modes))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for k in sys.argv[1:]:evaluate(k)
