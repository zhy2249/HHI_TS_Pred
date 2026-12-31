"""E4.2 closure. Reconcile archived bytes, paired J, matched-prefix control and explicit pricing."""
from pathlib import Path
import argparse,json
from statistics import mean
from evaluate import RUN,ROOT,check,sha,save
from jcost import rows
from report import curves,ts
from ce import CE

def summarize(run,index,partial):
    root=run/'e42'
    out=root/'reports'
    points=rows(out/'points.csv')
    base={z['case']:z for z in rows(index/'CE_points.csv')}
    price={z['case']:z for z in rows(out/'flow.csv')}
    charges={z['case']:z for z in rows(out/'prefix_cost.csv')}
    paired=[]
    for x in points:
        key=x['case']
        meta=base[key]
        item=price[key]
        y={**x,'depth':'5_vs_4','qp':int(x['qp']),'anchor_rate_kbps':float(meta['test_rate_kbps']),
           'test_rate_kbps':float(x['test_rate_kbps']),'file0':int(meta['filet']),'filet':int(x['filet'])}
        for c in ts.METRICS[1:]:
            for b in ('anchor_','test_'):
                check(float(meta[b+c])==float(x[b+c]),'PSNR')
                y[b+c]=float(x[b+c])
        paired.append(y)
        folder=run/Path(x['test_source']).parent
        stamp=json.loads((folder/'result.json').read_text())
        check(stamp['verified'] and not stamp['source']['forced'] and
              stamp['source']['input']==x['anchor_sha'] and stamp['stream']==sha(folder/'test.bin')==x['stream_sha'] and
              stamp['source']['test4']==meta['stream_sha'] and stamp['flow']==sha(folder/'data.csv'),'identity')
        check(stamp['source']['decoder']==sha(root/'DecoderTrace') and
              stamp['source']['native']==sha(ROOT/'build/atg_e42-on/bin/ObservedPath'),'build')
        check((folder/'capture/decode.log').read_text().count('(OK)')==32,'hash')
        a=rows(folder/'data.csv');p=rows(folder/'prefix.csv')
        check(len(a)==len(p)==32 and sum(int(z['bits5']) for z in a)==int(item['bits5']),'boundaries')
        for i,(z,w) in enumerate(zip(a,p)):
            m=int(z['mask'])
            costs=[int(z[f'mask{j}']) for j in range(16)]
            check(costs.index(min(costs))==m and min(costs)==int(w['best_tail']) and
                  int(z['tag_delta'])<=1 and int(z['wire5'])<=min(int(z['wire4']),int(z['wire0']))+1,'competition')
            check(int(z['wire5'])==int(w['best_tail']) and int(z['wire0'])>=int(z['min_payload']),'byte closure')
            for suffix in ('ev','rbsp'):
                name=f'{i}.{suffix}'
                check(sha(folder/'expected'/name)==sha(folder/'capture'/name),'trace')
        check(sum(8*(int(z['best_prefix'])-int(z['best_tail'])) for z in p)==int(charges[key]['selector_saving']),'prefix')
    direct,one,avg=curves(paired)
    if direct:
        save(out/'vs4_curves.csv',direct)
        save(out/'vs4_qp.csv',one)
    if not partial:check(len(paired)==56 and len(direct)==28 and all(x['status']=='complete' for x in direct),'pair count')
    matrix=[]
    for tag,file in [('fixed','CE_curves'),('chosen','curves'),('vs4','vs4_curves'),('prefix_vs_current','prefix_curves'),
                     ('terminal_vs_prefix','prefix_curves')]:
        folder=index if tag=='fixed' else out
        if not (folder/(file+'.csv')).exists():continue
        data=[v for v in rows(folder/(file+'.csv')) if v['rate_basis']=='HHI' and
              (file!='prefix_curves' or v['depth']==tag)]
        for g in ('C','E','CE'):
            for side in ('A','B','AB'):
                v=[z for z in data if z['cohort'][-1] in side and CE[z['sequence']][0] in g]
                if len(v)!=sum(j[0] in g for j in CE.values())*len(side):
                    check(partial,'missing curves')
                    continue
                check(all(z['status']=='complete' for z in v),'curve')
                matrix.append(dict(method=tag,group=g,window=side,curves=len(v),
                              **{k:mean(float(t[k]) for t in v) for k in ts.BD}))
    if matrix:save(out/'comparison.csv',matrix)
    for m in matrix:
        if m['group']=='CE':print(m['method'],m['window'],round(m['bd_611_pct'],6))
    vals=list(price.values())
    meta={k:sum(int(z[k]) for z in vals) for k in ('bits0','bits4','bits5','better','equal','worse',
          'activation','costlier_than_current','marker_delta_bits',*(f'mask{i}' for i in range(16)))}
    meta.update(streams=len(vals),frames=len(vals)*32,min_width=min(int(t['min_width']) for t in vals),
                Jknown=sum(z['J5']!='' for z in vals),
                J5_better=sum(z['J5']!='' and float(z['J5'])<0 for z in vals),
                J5_vs4_better=sum(z['J5']!='' and float(z['J5'])<float(z['J4']) for z in vals),
                J5_vs4_worse=sum(z['J5']!='' and float(z['J5'])>float(z['J4']) for z in vals))
    for k in ('selector_saving','matched_saving','same_mask_raw_extra','different_mask','prefix_better','prefix_equal'):
        meta[k]=sum(int(z[k]) for z in charges.values())
    save(out/'totals.csv',[meta])
    print(meta)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--index',type=Path,required=True)
    p.add_argument('--partial',action='store_true')
    a=p.parse_args()
    summarize(a.run,a.index,a.partial)
