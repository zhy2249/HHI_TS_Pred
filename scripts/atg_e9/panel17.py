from clocks import *
from combine import inventory
import clocks,fcntl
def run(group):
    assert os.sched_getaffinity(0)=={10}
    inputs={k:(sc,n,p)for sc,k,n,p in inventory() if sc in ('main','classB','history','unseen32','freshB')}
    clocks.bycase=lambda:inputs
    roster17=dict(roster)
    roster17.update({'S16-35':('s16_expandB',r/'versions/S16',35),'S17-36':('s17_cut',r/'versions/S17',36),
                     'S17-37':('s17_budget',r/'versions/S17',37),'S17-38':('s17_coeff',r/'versions/S17',38)})
    keys={'pilot17':pilot,'long17':['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37'],
          'ritual17':[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]}['long17'if group=='repeat17'else group]
    root=r/'clocks'/group
    if (root/'means.csv').exists():return
    if root.exists():root.rename(root.with_name(group+'_partial_'+str(time.time_ns())))
    clocks.clocks(group,keys,roster17,len(roster17))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for k in sys.argv[1:]:run(k)
