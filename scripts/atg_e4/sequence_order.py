"""Descriptive order of scoring for E4.2. Later points share sources with the first group."""
import argparse
from pathlib import Path
from statistics import mean
from jcost import rows
from evaluate import check,save

def by_completion(folder):
    first=set((Path(__file__).parent/'freeze/first_tail_cases.txt').read_text().splitlines())
    check(len(first)==39,'pilot list')
    data=rows(folder/'flow.csv')
    pref={x['case']:x for x in rows(folder/'prefix_cost.csv')}
    check(len(data)==56 and {x['case'] for x in data}==set(pref) and first<=set(pref),'matched inputs')
    out=[]
    for name in ['first39','later17','all']:
        subset=[x for x in data if name=='all' or (x['case'] in first)==(name=='first39')]
        p=[pref[x['case']] for x in subset]
        for a,b in zip(subset,p):
            check(a['case']==b['case'] and a['bits5']==b['bits_tail'],'rate')
        count=lambda col:sum(int(x[col]) for x in subset)
        base=count('bits4')
        d=count('bits5')-base
        frac=[100*(int(x['bits5'])/int(x['bits4'])-1) for x in subset]
        out.append(dict(phase=name,points=len(subset),frames=len(subset)*32,
                        improved_points=sum(y<0 for y in frac),worse_points=sum(y>0 for y in frac),
                        better_frames=count('better'),equal_frames=count('equal'),worse_frames=count('worse'),
                        bits4=base,bits5=count('bits5'),saved_vs4=-d,
                        mean_point_delta_pct=mean(frac),pooled_delta_pct=100*d/base,
                        saved_vs_explicit=sum(int(x['selector_saving']) for x in p),
                        known_J=sum(bool(x['J5']) for x in subset),
                        better_J=sum(bool(x['J5']) and float(x['J5'])<float(x['J4']) for x in subset),
                        worse_J=sum(bool(x['J5']) and float(x['J5'])>float(x['J4']) for x in subset)))
    check(out[0]['points']==39 and out[1]['points']==17 and out[0]['frames']==1248,'sample groups')
    save(folder/'completion_order.csv',out)
    print(out[1])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--terminal',type=Path,required=True)
    by_completion(parser.parse_args().terminal)
