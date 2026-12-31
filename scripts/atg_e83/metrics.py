"""Retain falsification sets and decompose integer prices from independent replays."""
from rd import dump
from pathlib import Path
import sys,json,csv,collections,math
root,out=map(Path,sys.argv[1:3])
ref='selected'
def load(file):return list(csv.DictReader(file.open()))
def totals(rows,fields):
 d=collections.defaultdict(collections.Counter)
 for z in rows:
    for f in fields:d[z['model']][f]+=float(z[f])
 return d
overall=[];group=[];cost=[];pocs=[];windows=[]
for name,stem in [('main','main'),('history','history'),('stability','finaldev')]:
    rows=load(root/('ab-'+name)/'frames.csv')
    families=load(root/('ab-'+name)/'groups.csv')
    for k in sorted(set(z['group'] for z in families)):
        z=totals([x for x in families if x['group']==k],['integer','n','nll'])
        group.append(dict(cohort=name,syntax=k,events=int(z[ref]['n']),base=z[ref]['integer'],
          **{model:z[ref]['integer']-v['integer'] for model,v in z.items() if model!=ref}))
    z=totals(rows,['integer','bits','nll','reg'])
    for model,v in z.items():
        overall.append(dict(cohort=name,model=model,regular=int(v['reg']),nominal_gain=z[ref]['nll']-v['nll'],
          integer_gain=z[ref]['integer']-v['integer'],payload_gain=int(z[ref]['bits']-v['bits']),payload_bits=int(v['bits'])))
    loc=json.loads((root/stem/'marked.json').read_text())
    for k in sorted(set(t['case'] for t in loc)):
        data={t['mode']:t for t in loc if t['case']==k}
        assert set(data)=={1,3,5,6} and all(t['verified'] for t in data.values())
        frames=[t for t in rows if t['case']==k]
        h=totals(frames,['integer','bits','nll','reg'])
        for m,model in [(5,'2_cutrefit'),(6,'2_sparse83')]:
            a=data[3];b=data[m]
            gain=h[ref]['bits']-h[model]['bits']
            assert gain==b['payload']-a['payload']
            net=a['bits']-b['bits'];esc=b['escape']-a['escape']
            assert net==gain+esc+a['sps']-b['sps']
            per=[y-x for x,y in zip(a['pic'],b['pic'])]
            cost.append(dict(cohort=name,case=k,profile=m,n=b['n'],events=int(h[ref]['reg']),
                nominal_gain=h[ref]['nll']-h[model]['nll'],integer_gain=h[ref]['integer']-h[model]['integer'],
                payload_gain=int(gain),epb_gain=esc,base_header=a['sps'],new_header=b['sps'],net_gain=net,
                i_gain=per[0],other_gain=sum(per[1:]),base_bits=a['bits'],bits=b['bits'],pct=-100*net/a['bits']))
            for j,n in enumerate(per):pocs.append(dict(cohort=name,case=k,profile=m,picture=j,vcl_saved=n))
    for k in sorted(set(t['case'] for t in rows)):
        y=totals([t for t in rows if t['case']==k],['bits'])
        for key in y:windows.append(dict(cohort=name,case=k,model=key,payload=int(y[key]['bits']),saved=int(y[ref]['bits']-y[key]['bits'])))
for key,data in [('ablation',overall),('families',group),('costs',cost),('pictures',pocs),('ablation_cases',windows)]:dump(out/(key+'.csv'),data)
for scope in ['main','history','stability']:
    for m in [5,6]:
        v=[z for z in cost if z['cohort']==scope and z['profile']==m]
        print(scope,m,' '.join(k+'='+str(round(sum(x[k] for x in v),2)) for k in ['events','nominal_gain','integer_gain','payload_gain','epb_gain','net_gain','base_bits','i_gain','other_gain']),sum(t['net_gain']>0 for t in v))
    print([(z['syntax'],round(z['2_cutrefit'],1))for z in sorted([v for v in group if v['cohort']==scope],key=lambda a:-a['2_cutrefit'])[:8]])
