"""Controlled decode panel. Run on one pinned / idle core only, no encodes in the same interval."""
from clocks import *
from combine import load,inventory
import clocks,more
def measure(group):
    eligible=['history','dev32','unseen32','main','classB','market','freshB']
    allInputs={k:(sc,n,p)for sc,k,n,p in inventory()if sc in eligible}
    clocks.bycase=lambda:allInputs
    exe=r/'versions/S2'
    roster0=dict(roster)
    roster0.update({'S2-high':('s2_high',exe,5),'S2-med':('s2_med',exe,6),'S2-lite':('s2_lite',exe,7)})
    keys=pilot
    if group.startswith('long'):
       keys=['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37']
    if group.startswith('ritual'):
       keys=[f'lowdelay_RitualDance_s256_f8_q{q}'for q in [22,27,32,37]]
    clocks.clocks(group,keys,roster0,5)
if __name__=='__main__':measure(sys.argv[1])

