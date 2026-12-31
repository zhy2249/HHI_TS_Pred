"""Compare the two frozen S3 candidates with Current, CP3 and S2 in one rotation."""
from clocks import *
from combine import load,inventory
import clocks,fcntl
def measure(group):
    assert os.sched_getaffinity(0)=={10}
    load()
    eligible=['history','dev32','unseen32','main','classB','market','freshB']
    inp={k:(sc,n,p)for sc,k,n,p in inventory()if sc in eligible}
    clocks.bycase=lambda:inp
    profiles=dict(roster)
    profiles.update({'S2-med':('s2_med',r/'versions/S2',6),'S3-8':('s3_synth',r/'versions/S3',8),'S3-9':('s3_rich',r/'versions/S3',9)})
    keys={'pilot3':pilot,'long3':['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37'],
          'ritual3':[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]}[group]
    if (r/'clocks'/group/'means.csv').is_file():return
    if (r/'clocks'/group).exists():
        folder=r/'clocks'/group
        folder.rename(r/'clocks'/(group+'_partial_'+str(time.time_ns())))
    clocks.clocks(group,keys,profiles,len(profiles))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for k in sys.argv[1:]:measure(k)
