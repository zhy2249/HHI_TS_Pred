from clocks import *
from combine import inventory
import clocks,fcntl
def run(group):
    assert os.sched_getaffinity(0)=={10}
    inputs={k:(sc,n,p)for sc,k,n,p in inventory() if sc in ('main','classB','history','unseen32','freshB')}
    clocks.bycase=lambda:inputs
    roster16=dict(roster)
    roster16.update({'S14-26':('s14_merge',r/'versions/S14',26),'S16-31':('s16_main',r/'versions/S16',31),
                     'S16-34':('s16_expand',r/'versions/S16',34),'S16-35':('s16_expandB',r/'versions/S16',35)})
    keys={'pilot16':pilot,'long16':['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37'],
          'ritual16':[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]}['long16'if group in ('plus16','repeat16')else group]
    if group=='plus16':
        roster16=dict(roster)
        roster16.update({'S14-26':('s14_merge',r/'versions/S14',26),'S14-28':('s14_plain',r/'versions/S14',28),
                         'S16-32':('s16_batch',r/'versions/S16',32),'S16-33':('s16_light',r/'versions/S16',33)})
    root=r/'clocks'/group
    if (root/'means.csv').exists():return
    if root.exists():root.rename(root.with_name(group+'_partial_'+str(time.time_ns())))
    clocks.clocks(group,keys,roster16,len(roster16))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    with (r/'clocks/timer.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for k in sys.argv[1:]:run(k)
