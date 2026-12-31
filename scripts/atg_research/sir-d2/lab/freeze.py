from base import *
one='pure2_08 hard2_08 soft2_08 pure1_08 pure1_36'.split()
two='tI_F8 tP_F8 jP_F8 tB_F8 tB0_F8 tL_F8 tA25_F8 tA40_F8 tA25_F4 uI_17 uI_28 uP_17 uP_28 uB_28 uA25_17 uA25_28 uA40_28 uH13_17 uH13_28 uH25_17 uH25_28 uH40_28 uR6_17 uR6_28 uR12_17 uR12_28 uR21_28 rH13_18 rH25_18 rH25_60 rR6_18 rR12_18 rR12_60 rF0_0 rF9_0'.split()
def lock():
 p=root/'freeze.json'
 memo={k:r for k in range(8)for r in [get(f'dev{k}_summary')]}
 dev={r['name']:r for k in memo for r in memo[k]}
 sha0={str(f.relative_to(root)):sha(f) for m in one+two for f in models.glob(m+'.*') if f.suffix in ['.indexed','.atlas','.eval']}
 assert all(x in dev and (models/(x+('.eval'if x in one else'.indexed'))).exists() for x in one+two)
 chosen={'near':'uP_17','dictionary':'uH25_28','balanced':'rH25_18','reads':'rR12_18','light':'uH40_28','exact':'tI_F8','analytic':'rF0_0','rebuild':'pure2_08'}
 d=dict(development='23 BVI source fit; 6 BVI source development, existing teacher saw all 29; no new measurement',targets=chosen,pilot=one,projected=two,files=sha0,full='main+extra separately, partial points only separately; 354 slots',common='11 families on 64; other gates retain unchanged parent',stat='equal QP within equal sequence-window, per configuration, positive nominal savings / actual recorded Current bits')
 if p.exists():assert pointer(p)==d
 else:write(p,json.dumps(d,indent=2)+'\n')
 save('development',[dev[k]for k in one+two]);print(sha(p))
if __name__=='__main__':lock()
