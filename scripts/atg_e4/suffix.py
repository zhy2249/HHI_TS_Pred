"""Audit the realized entropy payload and the exact matched-quality BD contributions."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse,math,subprocess
from evaluate import RUN,ROOT,save,check,sha
from jcost import rows
from ce import CE

def main(a):
    root=a.run
    program=root/'suffix'
    which=sha(program)
    names={}
    for rec in (root/'ctx.txt').read_text().splitlines():
        start,n,label=rec.split()
        for j in range(int(n)):names.setdefault(int(start)+j,label.split('[')[0])
    check(set(names)==set(range(1362)),'ctx coverage')
    w={e['case']:float(e['pp_per_bit']) for e in rows(a.report/'CE_transfer.csv')}
    sample=rows(a.report/'CE_points.csv')
    if not a.partial:check(len(sample)==len(w)==56,'complete CE')
    group=defaultdict(Counter)
    totals=[]
    for rec in sample:
        name=rec['case']
        coef=w.get(name,0.)
        dest=(root/rec['test_source']).parent
        src=dest/'current' if rec['reuse']=='False' else root/'windows'/name
        anchor=rows(dest/'detail.csv')
        marker=dest/'hybrid.sha'
        token=which+rec['detail_sha']
        if not marker.is_file() or marker.read_text()!=token:
            subprocess.run([program,src,dest/'captured',str(len(anchor)),dest],check=True)
        mix=rows(dest/'hybrid.csv')
        check(len(mix)==len(anchor)==32,name)
        for x,y in zip(anchor,mix):
            check(x['index']==y['index'] and x['k0']==y['k0'] and x['kt']==y['k1'] and
                  int(x['payload0'])-int(x['payloadt'])==int(y['lrB'])==int(y['rlB']) and
                  int(x['q15_0'])-int(x['q15_t'])==int(y['priceQ15']),'actual and synthetic '+name)
        by=defaultdict(Counter)
        for z in rows(dest/'hybrid_groups.csv'):
            by[names[int(z['context'])]].update({k:int(v) for k,v in z.items() if k!='context'})
        agg=Counter()
        for t in by.values():agg.update(t)
        check(agg['bins']==sum(int(x['regular']) for x in anchor) and
              agg['active']==sum(int(x['changes']) for x in anchor),'counts')
        sps=sum(int(x['sps']) for x in anchor)
        esc=sum(int(x['emulation']) for x in anchor)
        bill=int(rec['bit_diff'])
        check(sps+esc-agg['lrB']==sps+esc-agg['rlB']==bill,'total syntax charge')
        ideal=agg['priceQ15']/32768
        gap=sum(abs(v['lrB']-v['rlB']) for v in by.values())/2
        totals.append(dict(case=name,sequence=rec['sequence'],window=rec['cohort'][-1],qp=rec['qp'],
                           regular=agg['bins'],rowChanged=agg['active'],shiftImpactEither=agg['moved'],
                           idealSavedQ15=ideal,shiftSaved=agg['lrK'],payloadSaved=agg['lrB'],
                           halfL1_order_bits=gap,sps_cost=sps,escape_cost=esc,net_saved=-bill,
                           sign_lr_bits=by['SignPredFlag']['lrB'],sign_rl_bits=by['SignPredFlag']['rlB']))
        for key,bits in [('header_SPS',sps),('VCL_escape',esc)]:
            by[key].update(lrB=-bits,rlB=-bits)
        for k,y in by.items():
            for g in [rec['cls'],'CE']:
                out=group[g,k]
                out.update(y)
                if name in w:
                    out['bd_lr']-=coef*y['lrB']
                    out['bd_rl']-=coef*y['rlB']
        marker.write_text(token)
    save(a.report/'CE_substitution.csv',totals)
    out=[]
    for (g,k),c in sorted(group.items()):
        factor=2*sum(v[0] in g for v in CE.values())
        out.append(dict(scope=g,context_set=k,bins=c['bins'],estimated_saved=c['priceQ15']/32768,
                        left_saved=c['lrB'],right_saved=c['rlB'],mid_saved=(c['lrB']+c['rlB'])/2,
                        left_pp=c['bd_lr']/factor if not a.partial else '',right_pp=c['bd_rl']/factor if not a.partial else '',
                        mid_pp=(c['bd_lr']+c['bd_rl'])/2/factor if not a.partial else ''))
    save(a.report/'CE_context.csv',out)
    for g in ['C','E','CE']:
        v=[t for t in out if t['scope']==g]
        if not v:continue
        if not a.partial:
            avg=next(float(z['bd_611_pct']) for z in rows(a.report/'CE_means.csv') if z['rate_basis']=='HHI' and
                     z['windows']=='AB' and z['subset']==g)
            for direction in ('left_pp','right_pp','mid_pp'):
                check(abs(sum(z[direction] for z in v)-avg)<1e-8,'BD recovery')
        print(g,'net bits saved',sum(x['mid_saved'] for x in v),
              'top',[(t['context_set'],t['mid_saved']) for t in sorted(v,key=lambda x:-x['mid_saved'])[:6]])
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',type=Path,default=RUN)
    parser.add_argument('--report',type=Path,required=True)
    parser.add_argument('--partial',action='store_true')
    main(parser.parse_args())
