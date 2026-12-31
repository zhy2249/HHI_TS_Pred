"""Check the paired-control logs and per-decision evidence before publishing derived tables."""
import argparse
import json
import math
import re
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
from evaluate import ROOT,RUN,check,sha,save,observations
from jcost import rows
from ce import CE
from report import ts

def timings(run,folder,depth):
    local=run if depth==4 else run/'e42'
    for mode,card in [('decode',120),('encode',16 if depth==4 else 8)]:
        visits=rows(local/'timing'/f'{mode}_individual.csv')
        check(len(visits)==card,(depth,mode,card))
        groups=defaultdict(list)
        for r in visits:
            file=run/r['path']
            profile=int(r['depth'])
            target='off' if profile==0 else 'on'
            app=('Encoder' if mode=='encode' else 'Decoder')+'App'
            binary=ROOT/'build'/('atg_e42-on' if profile==5 else 'atg_e4-'+target)/'bin'/app
            check(r['log']==sha(file) and r['binary']==sha(binary),file)
            text=file.read_text()
            check('E4RD ' not in text and 'E4END ' not in text and 'E42TAG ' not in text and
                  'TS_FIXED_PREDICTOR=current' in text and 'Total Time:' in text,'timing mode')
            check(float(r['wall'])>0 and float(r['cpu'])>0 and
                  abs(float(r['cpu'])-float(r['user'])-float(r['system']))<1e-7,'CPU')
            if mode=='encode':
                check(f'compiled={int(profile>0)} depth={profile}' in text and
                      sha(file.with_suffix('.bin'))==r['stream'] and
                      file.with_suffix('.dec.log').read_text().count('(OK)')==4,'encode control')
                observations(file,4)
            else:
                record=run/'verified/archive/d4'/r['case']/'result.json'
                if profile==5:record=run/'e42/streams'/r['case']/'result.json'
                info=json.loads(record.read_text())
                check(text.count('(OK)')==32 and r['stream']==info['stream' if profile else 'original'] and
                      (profile==0 or f'SPS depth={profile}' in text),'decode control')
            groups[r['case'],r['block']].append(r)
        for group in groups.values():
            check([int(x['depth']) for x in group] in [[0,depth,depth,0],[depth,0,0,depth]],'order')
            check([int(x['order']) for x in group]==[0,1,2,3] and len({x['samples'] for x in group})==1,'sample equality')
            check(len({x['core'] for x in group})==1,'CPU pin')
        for suffix in ('individual','blocks','timing'):
            name=f'{mode}_{suffix}.csv'
            data=rows(local/'timing'/name)
            if suffix=='timing':
                for r in data:
                    total=[sum(float(v['cpu']) for v in visits if v['case']==r['case'] or r['case']=='pooled'
                               if int(v['depth'])==d) for d in [0,depth]]
                    check(math.isclose(total[0],float(r['cpu0'])) and math.isclose(total[1],float(r['cpu'+str(depth)]))
                          and abs((total[1]/total[0]-1)*100-float(r['cpuPct']))<1.e-8,'timing sums')
            save(folder/name,data)
        print('validated timing',depth,mode,card,'applications')

def real_trials(run,tail):
    root=run/'e42'
    q=json.loads((root/'nativeCheck/paired.json').read_text())
    src=root/'native'/q['case']
    recs=[]
    for method in (0,5):
        f=src/f'd{method}'
        meta=json.loads((f/'result.json').read_text())
        check(q['decoded_sha']==sha(f/'decode.yuv') and
              q['current_sha' if method==0 else 'test_sha']==sha(f/'stream.bin'),'native sample')
        check(meta['run']['encoder']==sha(ROOT/'build/atg_e42-on/bin/EncoderApp') and
              meta['run']['decoder']==sha(ROOT/'build/atg_e42-on/bin/DecoderApp'),'native binary')
        check(meta['log']==sha(f/'encode.log') and meta['audit']==sha(f/'audit.log'),'native log identity')
        z=(f/'audit.log').read_text().splitlines()
        recs.append([x for x in z if x.startswith(('E4RD ','E4END '))])
        if method:
            check([int(x.split()[-1]) for x in z if x.startswith('E42TAG ')]==q['selectors'],'native tags')
        frame,rate,qual=observations(f/'encode.log',4)
        check(sum(int(x[2]) for x in frame)==q['bits'][method!=0] and rate==q['rate'][method!=0],'native prices')
    check(recs[0]==recs[1] and len(recs[0])==q['tree_and_cut_lines'] and
          q['test_sha']==sha(root/'nativeCheck/test.bin'),'direct encoder match')
    forced=root/'forced/RaceHorsesC_s32_q22'
    tags=[int(x['mask']) for x in rows(forced/'data.csv')]
    check(tags==list(range(16))*2 and (forced/'capture/decode.log').read_text().count('(OK)')==32,'forced tags')
    for i in range(32):
        for ext in ('ev','rbsp'):
            check(sha(forced/'capture'/f'{i}.{ext}')==sha(forced/'expected'/f'{i}.{ext}'),'forced bytes')
    for part in ('current','capture'):
        check((root/'nativeCheck'/part/'decode.log').read_text().count('(OK)')==4,'direct decoder')
    (tail/'paired.json').write_text(json.dumps(q,indent=2)+'\n')
    print('direct record and all selector IDs verified')

def primary(run,folder):
    ref=rows(folder/'CE_points.csv')
    info=rows(folder/'CE_flow.csv')
    splits=rows(folder/'CE_substitution.csv')
    check(len(info)==len(ref)==len(splits)==56,'record count')
    seen=set()
    for q,s,z in zip(ref,info,splits):
        tag=q['case'];seen.add(tag)
        check(s['case']==z['case']==tag and s['netDelta']==q['bit_diff'] and
              int(z['net_saved'])==-int(q['bit_diff']),'substitution')
        check(q['anchor_sha']!=q['stream_sha'],'different streams')
        f=run/Path(q['test_source']).parent
        check((f/'captured/decode.log').read_text().count('(OK)')==32,'decoder')
        if q['native_pair']=='True':
            check(q['cohort']=='CE-A' and q['sequence'] in ('BQMall','FourPeople') and q['qp']=='32','native list')
    check(len(seen)==56,'duplicate')
    cp=rows(folder/'CE_context.csv')
    matrix=rows(folder/'CE_means.csv')
    for g in ('C','E','CE'):
        c=[x for x in cp if x['scope']==g]
        b=next(float(x['bd_611_pct']) for x in matrix if x['subset']==g and x['windows']=='AB' and x['rate_basis']=='HHI')
        for order in ('left','right','mid'):
            check(abs(sum(float(z[order+'_pp']) for z in c)-b)<1.e-8,'BD telescope')
        iv=[x for x in rows(folder/'CE_transfer.csv') if CE[x['sequence']][0] in g]
        check(abs(mean(float(x['pp611']) for x in iv)*4-b)<1.e-8,'QP allocation')
    check(all(v['comparison']=='identical' for v in rows(folder/'native_replay.csv')) and
          len(rows(folder/'native_replay.csv'))==177,'replay')
    print('confirmed CE charges, QP allocation and all 177 independent emitters')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--final',type=Path,required=True)
    p.add_argument('--terminal',type=Path,required=True)
    p.add_argument('--skip-primary',action='store_true')
    a=p.parse_args()
    a.terminal.mkdir(exist_ok=True,parents=True)
    a.final.mkdir(exist_ok=True,parents=True)
    if not a.skip_primary:primary(a.run,a.final)
    real_trials(a.run,a.terminal)
    timings(a.run,a.final,4)
    timings(a.run,a.terminal,5)
