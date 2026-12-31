from clocks import *
from combine import inventory
import clocks,fcntl
def run(group):
    assert os.sched_getaffinity(0)=={10}
    inputs={k:(sc,n,p)for sc,k,n,p in inventory() if sc in ('main','classB','history','unseen32','freshB')}
    clocks.bycase=lambda:inputs
    roster14=dict(roster)
    roster14.update({'S10-20':('s10_pairLite',r/'versions/S10',20),'S13-24':('s13_lite',r/'versions/S13R1',24),
                     'S14-26':('s14_merge',r/'versions/S14',26),'S14-28':('s14_plain',r/'versions/S14',28)})
    keys={'pilot14':pilot,'long14':['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37'],
          'ritual14':[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]}['long14'if group=='plus14'else group]
    if group=='plus14':
        roster14=dict(roster)
        roster14.update({'S13-22':('s13_high',r/'versions/S13R1',22),'S14-27':('s14_both',r/'versions/S14',27),
                         'S14-29':('s14_delta',r/'versions/S14',29),'S14-30':('s14_peak',r/'versions/S14',30)})
    root=r/'clocks'/group
    if (root/'means.csv').exists():return
    if root.exists():root.rename(root.with_name(group+'_partial_'+str(time.time_ns())))
    clocks.clocks(group,keys,roster14,len(roster14))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for k in sys.argv[1:]:run(k)
