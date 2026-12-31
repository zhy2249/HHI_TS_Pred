from nineteen import *
def seal():
 prev=pub18/'frozen.json'
 assert sha(prev)=='fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3'
 old=json.loads(prev.read_text())
 for k,x in old['files'].items():assert sha(root/k)==x
 assert len({r['seq']for r in co.values()})==29 and all(len({v['part']for v in g})==1 for g in by(list(co.values()),lambda r:r['seq']).values())
 assert all(len(tab19('digest_'+z))==n and all(co[r['i']]['part']==z for r in tab19('digest_'+z)) for z,n in [('select',25),('train',77)])
 assert len(tab19('precheck'))==8
 assert all(r['label']=='Gate19'and co[r['i']]['part']=='select'for r in tab19('precheck'))
 z={r['i']:r for r in tab19('preserve') if r['code']=='13'}
 assert len(z)==25 and all(co[i]['part']=='select'for i in z)
 assert all(r['digest']==z[r['i']]['hash']for r in tab19('precheck'))
 assert all(z[r['i']]['hash']==r['hash'] for r in tab19('timing') if r['code']=='13')
 modes=tab19('policies');x=modes[1]
 assert x['label']=='cut2'and bytes.fromhex(x['mask'])==(work19/'rules.dat').read_bytes()[49:98]
 assert ','.join(map(str,bytes.fromhex(x['mask']))) in (lab19/'route19.hpp').read_text()
 candidates=[z for z in tab19('preserve_average')if z['code']=='13']
 assert len(candidates)==2 and max(float(q['fee'])for q in candidates)<.03
 assert float(next(v['pct']for v in tab19('timing_summary')if v['cfg']=='both'and v['code']=='13'))<96.
 files=[prev,t/'cohort.csv',root/'SIR-D6-v3.md',work18/'Wave18.bin',work18/'Gate18.bin',lab18/'gate18.hpp',lab18/'bank18.hpp',lab18/'path18.hpp',lab18/'run18.hpp',lab18/'driver18.hpp',lab16/'Sum384.inl',work16/'Z4.data',work19/'Vlc19.cpp',root/'path2/work/StageBin.cpp',work19/'rules.dat']
 files.extend(lab19/k for k in 'driver19.hpp make19.py port19.py pre19.py decoder19.cpp replay19.cpp route19.hpp scope19.cpp light19.cpp priority19.py assign19.py timer19.cpp timing19.py fast19.hpp seal19.py charge19.py'.split())
 files.extend(tb19/(k+'.csv')for k in 'policies units digest_select digest_train preserve_average diagnosis impact_average timing_summary precheck'.split())
 v=dict(identity='SIR-D6-19-R1',label='Gate19',signal='0xd697',mask=x['mask'],base='Wave18',fixed=47412+49,selection='Use 19 BVI sources to order path heads by the probability divergence per visit. The intermediate mask with a preserved path entry and a reduced drive (code 13) saved about 5 percent of predictor time, with under 0.03 pp extra payload on both configurations of 4 BVI development sources. No packet change.',validation='Check 35 historical BVI verification streams. If both configuration means are within 0.07 pp of Wave18, use 44 existing short CTC streams, verify native decode and time Current, 567, Wave18, Gate19 at six paired points. CTC is excluded from selection. No fresh video encodes.',files={str(f.relative_to(root)):sha(f)for f in files})
 d=pub19/'frozen.json';s=json.dumps(v,indent=2)+'\n'
 if d.exists():assert d.read_text()==s
 else:put(d,s)
 print(sha(d))
if __name__=='__main__':seal()
