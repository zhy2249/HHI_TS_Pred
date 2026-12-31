"""Checked E4 catalog. Each entry identifies a unique source file and experiment."""
import argparse
from collections import defaultdict
import json
import re
import sys
from pathlib import Path
from statistics import mean
from evaluate import ROOT,RUN,DEFAULT,D,QPS,save,check,sha,observations,rewrite
from jcost import reconcile,rows,balance
import ce
sys.path.insert(0,str(ROOT/'scripts'))
import ts_results_ledger as ts

def catalog(run):
    for line in (run/'split.txt').read_text().splitlines():
        key,group,n=line.split()
        seq=re.match(r'(?:full_)?([A-Za-z]+)_',key).group(1)
        qp=int(re.search(r'_q(\d+)',key).group(1))
        for d in range(1,5):
            yield 'archive',['fit','screen','aux'][int(group)],seq,qp,key,int(n),d
    for seq in ['BasketballPass','BQSquare']:
        yield 'diagnostic','offcenter',seq,27,f'{seq}_s96_q27',32,4
    yield 'native','LB32','BasketballPass',27,'LB_BasketballPass_s96_f32_q27',32,4
    yield 'native','RA33','RaceHorses',37,'RA_RaceHorses_s128_f33_q37',33,4
    for s,k,q in ce.plan():
        if not ce.archive(s,k,q):
            yield 'CE','CEnew',s,q,ce.key(s,k,q),32,4

def records(run,inbox,phase,cohort,seq,qp,key,n,dep,deep):
    binary=run/'frozen' if (run/'frozen/EncoderApp').is_file() else ROOT/'build/atg_e4-on/bin'
    def cfg_digest(rel):
        exact=run/'frozen'/rel
        if not exact.is_file():return sha(ROOT/rel)
        check(exact.read_bytes().replace(b'\r\n',b'\n')==(ROOT/rel).read_bytes().replace(b'\r\n',b'\n'),rel)
        return sha(exact)
    folder=run/'verified'/phase/f'd{dep}'/key
    r=folder/'result.json'
    z=json.loads(r.read_text())
    is_pair=phase=='native'
    if phase=='CE':
        start=int(re.search(r'_s(\d+)',key).group(1))
        is_pair=(seq,start,qp) in ce.PROBES
    check(z['frames']==n and z['depth']==dep and z['checked'] and z['native']==is_pair,r)
    check(z['reader']==sha(run/'DecoderTrace') and z['emitter']==sha(run/'emit'),r)
    check(z['stream']==sha(folder/'test.bin') and z['detail']==sha(folder/'detail.csv'),r)
    audit=None
    original=folder/'current'
    if phase in ('archive','diagnostic'):
        src=inbox/key/'Current.bin'
        log=src.parent/'original.log'
        if phase=='archive':original=run/'windows'/key
        ext=json.loads((inbox/'identity.json').read_text())['streams'][key]
        check(ext['files']['Current.bin']==z['original'] and ext['files']['original.log']==z['log'],r)
    elif phase in ('native','CE'):
        if phase=='CE':
            src=run/'ce'/ce.case(seq,start,qp)/'d0/stream.bin'
            expected=['LB',seq,start,n,qp]
        else:
            src=run/'native'/key/'d0/stream.bin'
            expected=[cohort[:2],seq,96 if cohort=='LB32' else 128,n,qp]
        log=src.parent/'encode.log'
        audit=src.parent/'audit.log'
        for depth in ((0,dep) if is_pair else (0,)):
            a=src.parent.parent/f'd{depth}'
            v=json.loads((a/'result.json').read_text())
            check(v['stream']==sha(a/'stream.bin')==z['original' if not depth else 'stream'],r)
            check(sha(a/'audit.log')==v['audit']==sha(audit) and
                  sha(a/'decode.yuv')==v['decode']==sha(src.parent/'decode.yuv'),r)
            check(sha(a/'encode.log')==v['log'] and (a/'decode.log').read_text().count('(OK)')==n,r)
            check(v['run']['case']==expected and v['run']['encoder']==sha(binary/'EncoderApp')
                  and v['run']['decoder']==sha(binary/'DecoderApp')
                  and v['run']['cfg']==cfg_digest(('cfg/encoder_'+('lowdelay' if expected[0]=='LB' else 'randomaccess')+'_nx2High.cfg'))
                  and v['run']['sequence']==cfg_digest(f'cfg/per-sequence/{seq}.cfg') and
                  v['run']['depth']==depth and v['run']['audit'] and
                  f'compiled=1 depth={depth}' in (a/'encode.log').read_text(),r)
    else:
        raise ValueError(phase)
    check(z['original']==sha(src) and z['log']==sha(log),r)
    check(z['partial']==key.startswith('full_'),r)
    pic,br,quality=observations(log,n,z['partial'])
    check(quality==z['psnr'] and abs(br-z['rate'][0])<0.000051,r)
    candidate=folder/'captured'
    for p,digest in ((original,z['original']),(candidate,z['stream'])):
        body=(p/'decode.log').read_text()
        check(json.loads((p/'identity.json').read_text())['stream']==digest and
              body.count('(OK)')==n and all(t[-1] in body for t in pic),p)
    if deep:
        rebuilt,sps,vcl,bits=rewrite(src.read_bytes(),original,folder/'expected',n,dep)
        check(bits==z['bits'] and rebuilt==(folder/'test.bin').read_bytes(),r)
        for i,x in enumerate(rows(folder/'detail.csv')):
            check(int(x['poc'])==int(pic[i][0]) and int(x['bits0'])==int(pic[i][2]) and
                  int(x['bitst'])==int(pic[i][2])+sps[i]+vcl[i],r)
            for suffix in ('ev','rbsp'):
                fn=f'{i}.{suffix}'
                check(sha(candidate/fn)==sha(folder/'expected'/fn),r)
    common=dict(cohort=cohort,sequence=seq,depth=dep,case=key,qp=qp)
    stats=dict(**common,**reconcile(folder,z,audit))
    if audit:
        count=8 if phase=='native' else {'C':28,'E':60}[ce.CE[seq][0]]
        check(stats['ctus']==n*count,'CTU resolution')
    raw=dict(**common,frames=n,fps=z['fps'],native_pair=z['native'],partial=z['partial'],
             **{'anchor_'+k:v for k,v in zip(ts.METRICS,[z['rate'][0],*quality])},
             **{'test_'+k:v for k,v in zip(ts.METRICS,[z['rate'][1],*quality])},
             anchor_record_status='pass',test_record_status='pass',status='measured',
             bit_diff=z['bits'][1]-z['bits'][0],rate_pct=100*(z['bits'][1]/z['bits'][0]-1),
             file0=z['file_bits'][0],filet=z['file_bits'][1],
             anchor_source='/'.join(log.parts[-2:]) if phase in ('archive','diagnostic') else str(log.relative_to(run)),
             test_source=str(r.relative_to(run)),anchor_sha=z['original'],stream_sha=z['stream'],detail_sha=z['detail'])
    check(raw['bit_diff']==raw['filet']-raw['file0'],r)
    return raw,stats

def curves(raw):
    groups=defaultdict(list)
    for row in raw:
        if row['cohort'] in ('fit','screen','CE-A','CE-B'):
            groups[row['cohort'],row['sequence'],row['depth']].append(row)
    result=[];each=[];avg=[]
    for (group,seq,d),points in sorted(groups.items()):
        if len(points)!=4:continue
        meta=dict(cohort=group,sequence=seq,depth=d)
        for file in (False,True):
            scope={**meta,'rate_basis':'all_bytes' if file else 'HHI'}
            data=[v.copy() for v in points]
            if file:
                for x in data:
                    for tag,k in [('anchor','file0'),('test','filet')]:
                        x[tag+'_rate_kbps']=int(x[k])*int(x['fps'])/1000/int(x['frames'])
            score=ts.sequence_result(data)
            check(score['status'] in ('invalid','complete'),scope)
            result.append({**scope,**score})
            if not file:
                for q in QPS:each.append(dict(**scope,**ts.qp_result(data,q)))
    for group,d,basis in sorted({(v['cohort'],v['depth'],v['rate_basis']) for v in result}):
        coll=[v for v in result if (v['cohort'],v['depth'],v['rate_basis'])==(group,d,basis)]
        ok=[v for v in coll if v['status']=='complete']
        avg.append(dict(cohort=group,depth=d,rate_basis=basis,valid=len(ok),total=len(coll),
                        **{k:mean(x[k] for x in ok) if ok else '' for k in ts.BD}))
    return result,each,avg

def summarize(rows_,scope):
    out=[]
    for g,d in sorted({(r['cohort'],r['depth']) for r in rows_}):
        sample=[r for r in rows_ if r['cohort']==g and r['depth']==d]
        total={k:sum(t[k] for t in sample) for k in sample[0] if k not in ('case','lambdaMin','lambdaMax','maxScaledGap',
              'kappa','rho','sequence','cohort','qp','depth','weightedRatePct')}
        total['rho']=total['gained']/total['lost'] if total['lost'] else 'inf'
        if scope=='audit':
            total.update(kappa=total['Jgain']/total['Jloss'] if total['Jloss'] else 'inf',
                         maxScaledGap=max(v['maxScaledGap'] for v in sample),
                         meanWeightedRatePct=mean(v['weightedRatePct'] for v in sample))
        out.append(dict(cohort=g,depth=d,points=len(sample),pointsBetter=sum(v['netDelta']<0 for v in sample),
                        pooledPct=100*total['netDelta']/total['baseline'],**total))
    return out

def main(a):
    raw=[];cost=[];audits=[]
    out=a.dest
    out.mkdir(exist_ok=True,parents=True)
    for rec in catalog(a.run):
        phase,group,seq,q,key,n,d=rec
        if a.stage=='archive' and phase in ('native','CE'):continue
        r=a.run/'verified'/phase/f'd{d}'/key/'result.json'
        if a.stage=='available' and (not r.exists() or not r.stat().st_size):continue
        p,s=records(a.run,a.inbox,*rec,a.deep)
        raw.append(p)
        if 'ctus' in s:audits.append(s)
        cost.append({k:v for k,v in s.items() if k in list(s)[:list(s).index('worse')+1]})
    if a.stage=='all':check(len(raw)==177 and len(audits)==47,'incomplete target')
    seq,qp,avg=curves(raw)
    # Reuse exactly 11 non-fit points. Keep the 177-stream master index unique.
    selected=[]
    flow=[]
    bykey={(x['case'],x['depth']):(x,y) for x,y in zip(raw,cost)}
    for s,k,q in ce.plan():
        pair=bykey.get((ce.key(s,k,q),4))
        if pair is None:continue
        cls,early,late=ce.CE[s]
        meta=dict(cohort='CE-A' if k==early else 'CE-B',cls=cls,skip=k,reuse=ce.archive(s,k,q))
        for t,x in zip((selected,flow),pair):t.append({**x,**meta})
        check(pair[0]['frames']==32 and pair[0]['cohort'] in ('screen','CEnew') and k in (early,late),s)
    if selected:
        save(out/'CE_points.csv',selected)
        save(out/'CE_flow.csv',flow)
        curves_ce,sub_ce,av_ce=curves(selected)
        for file,data in [('CE_curves',curves_ce),('CE_single_qp',sub_ce),('CE_average',av_ce)]:
            if data:save(out/f'{file}.csv',data)
        if a.stage=='all':
            check(len(selected)==56 and len(curves_ce)==28 and len(sub_ce)==56 and sum(x['reuse'] for x in selected)==11
                  and all(x['status']=='complete' for x in curves_ce),'CE curves')
    if audits:
        save(out/'J.csv',audits)
        save(out/'J_pooled.csv',summarize(audits,'audit'))
    for file,data in [('points',raw),('flow',cost),('pooled',summarize(cost,'flow')),('curves',seq),
                      ('single_qp',qp),('average',avg)]:
        save(out/f'{file}.csv',data)
    print('checked',len(raw),'streams',len(audits),'J audits',len(seq)//2,'curves',flush=True)
    for row in avg:
        if row['rate_basis']=='HHI':print(*(row[k] for k in ['cohort','depth','valid',*ts.BD]))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--inbox',type=Path,default=DEFAULT)
    p.add_argument('--dest',type=Path,required=True)
    p.add_argument('--stage',choices=['archive','available','all'],default='all')
    p.add_argument('--deep',action='store_true')
    main(p.parse_args())
