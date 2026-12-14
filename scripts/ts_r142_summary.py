#!/usr/bin/env python3
"""Reconcile the R142 short-window delivery. All official averages remain unset when any curve is missing."""
import argparse
import csv
import json
from pathlib import Path
import statistics

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha,git
from ts_r85_point import load,verify
from ts_r142_macro import RESULT,WORK,BASE,REV
from ts_r142_delivery import CURRENT
from ts_r142_crossed import pair_ratio
from ts_target_scope import GROUPS,validate_roster,role
from ts_ra_curve_sensitivity import load_signed
from ts_panel_gap import panel,join_ra,receiver,summary
from ts_scope_times import aggregate

LB=RESULT.parent/'r114_budget/lb_ce7'
PARTS=('Y','U','V','weighted')
ORDINARY=('writer_c37','writer_race37')
WINDOWS={'fixed_c16':('C',33),'cactus37':('B',33),'mall65':('C',65),'party65':('C',65)}


def read(path):
    with path.open() as f:return list(csv.DictReader(f))


def groups(rows):
    out=[]
    for mode,subsets in [('RA',('C','B','A','ABC')),('LB',('C','E','CE','B','BCE'))]:
        roster=validate_roster(mode)
        for group in subsets:
            names={s for s,c in roster.items() if c in group}
            subset=[r for r in rows if r['configuration']==mode and r['sequence'] in names and r['complete_windows']]
            if len(subset)!=len({r['sequence'] for r in subset}):raise ValueError('duplicate sequence')
            whole=len(subset)==len(names)
            item=dict(mode=mode,frames=33 if mode=='RA' else 32,classes=group,
                      complete=len(subset),expected=len(names),status='complete' if whole else 'incomplete')
            for k in PARTS:
                item[k]=statistics.mean(r[k] for r in subset) if whole else ''
            if whole and abs(item['weighted']-(6*item['Y']+item['U']+item['V'])/8)>1e-12:
                raise ValueError('component aggregation')
            out.append(item)
    return out


def panels():
    base,l,lb,ld=panel(LB,'LB','R82',32)
    ra,r,rs,rd=join_ra(RESULT/'fixed_c16',[RESULT/'cactus37'],'R142',33)
    dep=receiver(LB,RESULT/'lb_ce7',142)
    meta=load(RESULT/'cohort_c16_b1/identity.json')
    if (meta['sources']!=dict(ra=rs,lb=lb) or dep!=meta['lb_receiver'] or
        summary('RA',r)!=meta['groups']['RA'] or summary('LB',l)!=meta['groups']['LB']):
        raise ValueError('panel or receiver changed')
    output=groups(base+ra)
    valid={(z['mode'],z['classes']):z for z in output}
    comp=[]
    for seq in validate_roster('RA'):
        if GROUPS[seq]!='C':continue
        left=next(row for row in base if row['sequence']==seq)
        right=next(row for row in ra if row['sequence']==seq)
        if not left['complete_windows'] or not right['complete_windows']:raise ValueError('missing class C curve')
        full=lambda row:{int(s) for s,q in json.loads(row['qps_per_start']).items() if sorted(q)==[22,27,32,37]}
        if full(left)!=full(right) or len(full(left))!=1:raise ValueError('different temporal coverage')
        comp.append(dict(sequence=seq,start=next(iter(full(right))),**{'ra_'+k:right[k] for k in PARTS},
                        **{'lb_'+k:left[k] for k in PARTS},gap_pp=right['weighted']-left['weighted']))
    gap=valid['RA','C']['weighted']-valid['LB','C']['weighted']
    if abs(gap-statistics.mean(x['gap_pp'] for x in comp))>1e-12:raise ValueError('pair identity')
    return output,comp,dict(matched_gap_pp=gap,matched_wins=sum(x['gap_pp']<=0 for x in comp),
                    lb_receipts=dep['cases'],excluded_d=len(ld)+len(rd),
                    needed_unseen_ra_mean_if_lb_ce_holds=meta['needed_ra_missing_mean_if_lb_mean_unchanged'])


def signed():
    build=load(RESULT/'build.json')
    if (build['source']!=REV or build['reference']!=CURRENT or build['programs']!=load(WORK/'native/identity.json')
        or build['programs']['tree']!=git('rev-parse',REV+':source')):
        raise ValueError('program identity')
    rows=[];known=set()
    for sub,(group,n) in WINDOWS.items():
        folder=RESULT/sub
        load_signed(folder,142,n)
        ref=load(folder/'identity.json')
        if ref['native']!=sha(WORK/'native/identity.json'):raise ValueError('different executable')
        pts={(t['name'],int(t['version'])):t for t in read(folder/'points.csv')}
        for t in read(folder/'paired.csv'):
            name=t['name'];seq=name.split('_')[1]
            a=pts[name,142];b=pts[name,136]
            if (role('RA',seq) not in ('primary','supplementary') or GROUPS[seq]!=group or
                int(a['frames'])!=n or int(a['same_reconstruction'])!=n or name in known):raise ValueError('point role')
            if (int(a['total'])-int(b['total'])!=int(t['total']) or int(a['frac_q15'])-int(b['frac_q15'])!=int(t['delta'])
                or sum(int(t[k]) for k in ('renorm','flush','escape','sps'))!=int(t['total'])):
                raise ValueError('inconsistent cost')
            known.add(name)
            rows.append(dict(name=name,group=group,frames=n,current_bits=int(a['bits']),delta_bits=int(a['total']),
                  same_pictures=int(a['same_reconstruction']),actual_pct=float(a['actual_pct']),
                  fee_prediction_pct=float(a['predicted_pct']),extra_bits_vs_r136=int(t['total']),
                  extra_price_vs_r136=int(t['delta'])/32768,changed=int(t['changed']),events=int(t['events']),
                  stream=ref['receipts'][name]['142']['bitstream']))
    direct={r['name']:r for r in read(RESULT/'direct19/points.csv')}
    if set(direct)!=known or any(int(direct[r['name']]['delta'])!=32768*r['extra_price_vs_r136'] for r in rows):
        raise ValueError('direct Lean comparison')
    return rows


def validate_extra(costs):
    proof=[]
    for arm in ORDINARY:
        data=load(RESULT/arm/'identity.json')
        match=next(t for t in costs if t['name']==data['name'])
        r=data['summary']
        raw,path=verify(WORK/'points'/data['name']/'candidate')
        if (not data['search_equal'] or data['receipts']['142']['normal_encoder']!=sha(path.parent/'ok.json')
            or r['delta_q15']!=32768*match['extra_price_vs_r136'] or r['bits_vs_current']!=match['delta_bits']
            or raw['outputs']['stream.bin']!=match['stream'] or r['bits_vs_r136']!=match['extra_bits_vs_r136']):
            raise ValueError('normal writer')
        proof.append(dict(name=data['name'],**r))
    macro=load(RESULT/'macro/identity.json')
    patches=load(RESULT/'enabled_patches.json')
    if macro['source']!=REV or macro['header']!=patches['active_header_sha256']:
        raise ValueError('macro identity')
    if macro['window_count']!=52 or macro['picture_count']!=1747:raise ValueError('macro coverage')
    lb=load(RESULT/'lb_normal/identity.json')
    if not lb['stream_equal'] or lb['frames']!=64:raise ValueError('ordinary LB outputs')
    return proof


def timing():
    dirs=[RESULT/'dec_d14a',RESULT/'dec_a26c_last']
    times=[]
    for group,n in [('C',33),('C',65),('B',33)]:
        rows,stats=aggregate(dirs,n,group)
        if stats['build']!=sha(WORK/'native/identity.json') or stats['encode']:raise ValueError('wrong program')
        times.append(dict(kind='decoder',method='alternating',group=group,frames=n,windows=stats['windows'],pairs=stats['pairs'],
                     cpu_ratio=stats['time_ratio_pct'],sequence_mean_ratio=stats['sequence_equal_pct']))
    ab=load(RESULT/'enc_a26c_ba/combined.json')
    if ab['build']!=sha(WORK/'native/identity.json') or ab['revision']!=REV:raise ValueError('encoder signature')
    for folder,order in [('enc_a26c_ab',['candidate','control']),('enc_a26c_ba',['control','candidate'])]:
        labels=load(RESULT/folder/'identity.json')['checks'][ab['case']]
        if labels['order']!=order or any(labels[k]!=ab[k] for k in ('boot','core','revision','build','streams')):
            raise ValueError('order or source')
    times.append(dict(kind='encoder_serial',method='sequential_variable_load',group='C',frames=33,windows=1,pairs=2,cpu_ratio=ab['cpu_pct'],
                      sequence_mean_ratio=ab['cpu_pct']))
    folder=RESULT/'cross_a26c'
    crossed=load(folder/'identity.json')
    if (any(crossed[k]!=ab[k] for k in ('boot','build','case','revision','streams')) or
        sha(folder/'exact.txt')!=crossed['proof'] or crossed['checked']!='metrics=2'):
        raise ValueError('different matched build, host or point')
    rows=read(folder/'pairs.csv')
    for q in rows:
        q.update(core=int(q['core']),wave=int(q['wave']),cpu=float(q['cpu']),wall=float(q['wall']))
        target=WORK/'cross_a26c'/f"cpu{q['core']}"/crossed['case']/q['arm']
        m,path=verify(target)
        if (m['boot']!=crossed['boot'] or m['affinity']!=[q['core']] or (path/'checkpoints').exists()
            or sha(target/'ok.json')!=q['receipt'] or m['outputs']['stream.bin']!=crossed['streams'][q['arm']]
            or any(m['times']['encode'][key]!=q[key] for key in ('cpu','wall'))):
            raise ValueError('different crossed encode')
    if any(abs(crossed[k]-v)>1e-10 for k,v in pair_ratio(rows).items()):
        raise ValueError('timing ratio mismatch')
    times.append(dict(kind='encoder',method='simultaneous_core_swap_geometric',group='C',frames=33,
                      windows=1,pairs=2,cpu_ratio=crossed['cpu_geometric_pct'],sequence_mean_ratio=crossed['cpu_geometric_pct']))
    return times


def main(out):
    table,comp,scope=panels()
    costs=signed()
    normal=validate_extra(costs)
    times=timing()
    out.mkdir(exist_ok=False,parents=True)
    for name,data in [('groups',table),('matched',comp),('points',costs),('normal',normal),('time',times)]:
        write_csv(out/(name+'.csv'),data)
    data=dict(implementation=REV,current=CURRENT,frozen=BASE,scope=scope,windows=len(costs),
        matched_reconstructions=sum(t['same_pictures'] for t in costs),all_ra_points_lower=all(t['delta_bits']<0 for t in costs),
        ra_branches='R142 vs retrained Current. Fixed decisions supported by two normal encodes.',
        limitation='Only short windows. Missing official means are blank. Single-point rates do not enter curve averages.',
        tables={q.name:sha(q) for q in sorted(out.glob('*.csv'))},
        inputs={str(p.relative_to(RESULT)):sha(p) for p in sorted(RESULT.rglob('*.json'))
                if p.parent not in (out,RESULT/'short_release')})
    publish_text(out/'identity.json',json.dumps(data,indent=2)+'\n')
    print(scope,times)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    main(p.parse_args().out.resolve())
