"""Numerical checks without any original video or entropy logs for E4.2 tables."""
from pathlib import Path
from statistics import mean
import sys
from quick_check import read,same
from evaluate import ROOT,check,QPS
from report import ts
from ce import CE

def check_tables(folder,partial=False):
    index={(x['cohort'],x['sequence'],int(x['qp'])):x for x in read(folder,'points')}
    side={x['case']:x for x in read(folder,'prefix_cost')}
    data=read(folder,'flow')
    if not partial:check(len(index)==len(side)==len(data)==56,'coverage')
    for rec in data:
        base=side[rec['case']]
        same(int(base['bits_prefix'])-int(base['bits_tail']),base['selector_saving'])
        check(int(rec['bits5'])==int(base['bits_tail']) and int(rec['bits4'])==int(base['bits4']) and
              int(rec['bits0'])==int(base['bits0']),'rate ledger')
        check(sum(int(rec[f'mask{i}']) for i in range(16))==32,'selector counts')
        check(sum(int(rec[k]) for k in ['better','worse','equal'])==32,'picture counts')
        check(int(rec['min_width'])>=64 and int(rec['max_marker_delta_bytes'])<=1,'escape and width')
    base_tot=read(folder,'totals')[0]
    for field in ('bits0','bits4','bits5','better','equal','worse','activation','costlier_than_current','marker_delta_bits'):
        same(sum(int(r[field]) for r in data),base_tot[field])
    tests=0
    for name in ['curves','single_qp','vs4_curves','vs4_qp','prefix_curves']:
        vals=read(folder,name)
        for r in vals:
            group=r['cohort'];seq=r['sequence']
            profile=r['depth']
            pair={'5':('bits0','bits_tail'),'5_vs_4':('bits4','bits_tail'),
                  'terminal_vs_prefix':('bits_prefix','bits_tail'),'prefix_vs_current':('bits0','bits_prefix')}[profile]
            new=[]
            for q in QPS:
                row=dict(index[group,seq,q])
                row['qp']=q
                x=side[row['case']]
                unit=int(row['fps'])/1000/int(row['frames'])
                extras=int(row['file0'])-int(x['bits0']) if r['rate_basis']=='all_bytes' else 0
                for tag,field in zip(('anchor','test'),pair):
                    row[tag+'_rate_kbps']=(int(x[field])+extras)*unit
                    for k in ts.METRICS[1:]:
                        row[tag+'_'+k]=float(row[tag+'_'+k])
                    same(row['anchor_psnr_y_db'],row['test_psnr_y_db'])
                new.append(row)
            score=ts.sequence_result(new) if 'qp' not in r else ts.qp_result(new,int(r['qp']))
            check(r['status']==score['status'] and r['status'] in ('complete','calculated'),'integral')
            for key in ts.BD:same(r[key],score[key])
            tests+=1
    for result in read(folder,'comparison'):
        test=result['method']
        if test=='fixed':continue
        data=read(folder,'curves' if test=='chosen' else 'vs4_curves' if test=='vs4' else 'prefix_curves')
        sample=[d for d in data if d['rate_basis']=='HHI' and d['cohort'][-1] in result['window'] and
                CE[d['sequence']][0] in result['group'] and (test in ('chosen','vs4') or d['depth']==test)]
        check(len(sample)==int(result['curves']),'subset')
        for key in ts.BD:same(result[key],mean(float(x[key]) for x in sample))
    print('verified',len(index),'selector results and',tests,'curve and point checks')
if __name__=='__main__':
    folder=ROOT/'docs/experiments/results/atg_e4_20261214/terminal' if len(sys.argv)==1 else Path(sys.argv[1])
    check_tables(folder,'--partial' in sys.argv)
