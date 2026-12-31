"""Summaries use the full pre-registered cohort. Filtering per syntax does not change its denominator."""
from pathlib import Path
import sys,collections,json,csv,re,statistics as st
from time85 import save
from totals import scores
from features import fields
here=Path(__file__).resolve().parent
def read(p):
    with p.open() as fp:return list(csv.DictReader(fp))
def dictionary(out):
    src=(here.parents[1]/'source/Lib/CommonLib/Atg85.h').read_text()
    tables={n:int(k) for n,k in re.findall(r'inline constexpr int8_t (tab_\w+)\[(\d+)\]',src)}
    assert len(tables)==108 and sum(tables.values())==5256
    names='Split SplitType Skip MergeFlag MergeIdx InterTools IntraMode Motion RootCBF CBF Last Group Sig Level LFNST MTS Sign TS Filter Other'.split()
    result=[];size=[]
    for line in (here/'final.spec').read_text().splitlines():
        profile,*laws=line.split()
        seen=set();cal=set()
        for phase,index in [('intra',0),('inter',-1)]:
            for g,z in enumerate(laws):
                v=z.split('/')[index]
                k=f'group{g}_{v}'
                block=re.search(rf'unsigned {k}\(.*?^\}}',src,re.M|re.S)
                if not block:
                    assert v=='I00'
                    s=''
                else:s=block.group()
                ts=set(re.findall(r'\btab_\w+',s))
                seen.update(ts)
                cnt=s.count('<<')
                if v[2]!='0':cal.add(g)
                result.append(dict(method=profile,phase=phase,group=g,name=names[g],rule=v,
                    terms=len(ts),tests=cnt,signed_bytes=sum(tables[t]for t in ts),
                    adaptive=int(v[2]),history=0 if v[0]=='I' else 1 if v[0]=='D' else 4,
                    terms_used=' '.join(sorted(ts))))
        size.append(dict(method=profile,arrays=len(seen),bytes=sum(tables[t]for t in seen),active_cells=len(cal),
                         live_history_bytes=12+16*len(cal)))
    assert set(tables)=={k for v in result for k in v['terms_used'].split()}
    save(out/'models.csv',result);save(out/'size.csv',size)
    print(size)
    return result

def report(r,out):
    table=dictionary(out)
    counters=read(out/'events.csv')
    methods=['E85-B','E85-H']; summaries=[];groups=[];windows=[];abl=[];switch=[]
    for scope in ['main','hold','history']:
        root=r/('ab-'+scope)
        base=scores(root);obs=scores(r/('cp-'+scope))
        assert all(base[k]==obs[k] for k in obs)
        assert len(base)==62 and len(base['f'])==8
        by=collections.defaultdict(collections.Counter)
        for v in read(root/'groups.csv'):
            group=int(v['g'])
            by[group][v['model']]+=float(v['integer'])
        for method in methods:
            p=method[-1]
            allv=[z for z in counters if z['profile']==method and z['scope']==scope]
            def n(v,k):return sum(int(x[k]) for x in v)
            count=n(allv,'regular')
            total=sum(base[method].values())
            gain=lambda k:sum(base[k].values())-total
            for phase in ('all','intra','inter'):
                part=[v for v in allv if phase=='all' or v['phase']==phase]
                summaries.append(dict(scope=scope,method=method,phase=phase,**{k:n(part,k) for k in
                        ['regular','changed','terms','cuts','calibrated','refresh','history4','history1','bypassModel']}))
            cross=0
            for g,cost in sorted(by.items()):
                a=[v for v in allv if int(v['group'])==g]
                if not a:continue
                label=a[0]['name'];size=n(a,'regular')
                cost85=cost[method];diff=cost['f']-cost85
                counter=p+'_restore'+str(g)
                marginal=gain(counter)
                cross+=marginal
                for row in [v for v in table if v['method']==method and int(v['group'])==g]:
                    cells=[x for x in a if x['phase']==row['phase']]
                    assert row['terms']*n(cells,'regular')>=n(cells,'terms')
                    assert row['tests']*n(cells,'regular')>=n(cells,'cuts')
                groups.append(dict(scope=scope,method=method,group=g,name=label,events=size,event_pct=100*size/count,
                    terms=n(a,'terms'),cuts=n(a,'cuts'),calibration=n(a,'calibrated'),refresh=n(a,'refresh'),
                    integer=cost85,vs_current_bits=cost['current']-cost85,vs_E82_bits=cost['e82']-cost85,
                    vs_F_bits=diff,per_1k_vs_F=1000*diff/size,restore_F_payload_cost_bits=marginal))
            lost=lambda z:gain(p+'_'+z)
            interaction=lost('noBaseCal')-lost('noBase')-lost('noCal')
            abl.append(dict(scope=scope,method=method,current_gain_bits=gain('current'),e41_gain_bits=gain('e41'),
                 e82_gain_bits=gain('e82'),f_gain_bits=gain('f'),full_bits=total,drop_cal=lost('noCal'),
                 drop_four=lost('noBase'),drop_both=lost('noBaseCal'),interaction=interaction,
                 staged_rounding=lost('staged'),neutral_states=lost('noState'),intra_only=lost('intra'),
                 inter_only=lost('inter'),halve_terms=lost('half'),sum_restores=cross,restore_overlap=gain('f')-cross))
            for k,bits in base.items():
                if not (k.startswith(p+'_') or k in ('current','e41','e82','f',method)):continue
                for case in sorted(bits):
                    windows.append(dict(scope=scope,method=method,case=case,intervention=k,bits=bits[case],
                        change_bits=bits[case]-base[method][case]))
            for ref in ('current','e41','e82','f'):
                for case in sorted(base[method]):
                    frames=read(r/('cp-'+scope)/'frames.csv')
                    def prices(m):
                        a=[v for v in frames if v['case']==case and v['model']==m]
                        return [sum(float(v[k])for v in a)for k in ('nominal','integer')]
                    def stream(m):
                        sub=('cp-' if m in methods else 'ref-')+scope
                        return next(x for x in read(r/sub/'streams.csv')if x['model']==m and x['case']==case)
                    z=stream(method);v=stream(ref)
                    gain1,gain2=[a-b for a,b in zip(prices(ref),prices(method))]
                    chk=int(v['bits'])-int(z['bits'])
                    rb=base[ref][case]-base[method][case]
                    extra=int(z['escape'])-int(v['escape'])
                    flag=int(z['signaling'])-int(v['signaling'])
                    assert rb+extra-flag==chk
                    switch.append(dict(scope=scope,method=method,case=case,reference=ref,nominal=gain1,
                       integer=gain2,payload=rb,escape_saved=extra,extra_marker=flag,net=chk))
    for k,z in [('event_summary',summaries),('cost_families',groups),('ablation',abl),('interventions',windows),('transfer',switch)]:save(out/(k+'.csv'),z)
    print('interventions',len(windows))
if __name__=='__main__':report(*map(Path,sys.argv[1:3]))
