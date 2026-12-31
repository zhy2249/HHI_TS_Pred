from seven import *
def freeze():
 assert sha(dist/'frozen.json')=='bdff71358cbdb30ce6f96b161215d5bf87b7b1410193db111fb00093b11d73ca'
 for f,h in json.loads((dist/'frozen.json').read_text())['files'].items():assert sha(root/f)==h,f
 x=tab7('integrity')
 assert len({u['i']for u in x})==len(x)==102 and {co[u['i']]['part']for u in x}=={'train','select'}
 assert all(len({q['part']for q in g})==1 for g in by(list(co.values()),lambda v:v['seq']).values())
 rows=[a for a in tab7('rollfusion')if a['model']=='one']
 assert len(rows)==2 and all(q['n']==q['win']and float(q['gain'])>0 for q in rows)
 files=[dist/'frozen.json',wk/'Fold16.bin',t/'cohort.csv',w7/'Edge4.int',srcdir/'trim.hpp',w7/'basis7.s8',w7/'out7q.u8',w7/'out7q.s8']
 files.extend(src7/s for s in 'plan.md collect7.cpp links7.hpp node7.hpp gram7.cpp fit7.py pool7.hpp pool7q.py mom7.cpp score7q.cpp front7.hpp front7.cpp engine7.hpp make7.py body7.hpp fusion7.hpp sweep7.cpp lock7.py'.split())
 files.extend(db/(s+'.csv')for s in 'integrity roll7 pooled_basis jointq pooled_headsq rollfusion ptfusion'.split())
 obj=dict(id='SIR-D6-07-R1',identity='0xD687',tag='Edge4',seed='Fold16 0xD646, frozen',params='source projection 4, presence + innovation, two edges summed, shared head, count normalization, merged log odds BEFORE mapping, no new sign sites',training='19 fit and 4 select BVI-DVC, 6 historical clips post-lock, all original weights unchanged, no CTC selection',protocol='35 historical BVI off-line arithmetic. If positive on both configurations use previously authorized 44 short windows with actual reconstructions and six timing points. Current 567 C8 Fold16 Edge4 on a fixed CPU per point, one warm and five measured orders.',files={str(f.relative_to(root)):sha(f)for f in files})
 fp=r7/'frozen.json'
 if fp.exists():assert json.loads(fp.read_text())==obj
 else:put(fp,json.dumps(obj,indent=2)+'\n')
 print(sha(fp))
if __name__=='__main__':freeze()
