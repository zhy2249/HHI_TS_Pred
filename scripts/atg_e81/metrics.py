"""Derived diagnostics only. Positive sign denotes saved bits."""
import csv,collections,json,sys,math,statistics
from pathlib import Path
from streams import count,sha
from ledger import dump
from validate import models
def load(p):return list(csv.DictReader(p.open()))
def sums(rows,col):
    z=collections.Counter()
    for r in rows:z[r['model']]+=float(r[col])
    return z
def study(root,out):
    cuts=[];overall=[];conv=[];details=[];split=[]
    for key,tag in [('devonly',None),('main','main'),('archive','extended'),('hold','prior')]:
        src=root/('isolate-'+key)
        groups=load(src/'groups.csv')
        frames=load(src/'frames.csv')
        for block in sorted(set(r['group'] for r in groups)):
            p=[r for r in groups if r['group']==block]
            a=sums(p,'integer')
            z=sums(p,'n')
            cuts.append(dict(set=key,group=block,count=int(z['current']),current=a['current'],e41=a['e41'],e8p=a['e8'],e81=a['selected'],
                 e41_gain=a['current']-a['e41'],e8p_over_e41=a['e41']-a['e8'],e81_over_e8p=a['e8']-a['selected']))
        a=sums(frames,'bits');n=sums(frames,'nll');v=sums(frames,'integer')
        for m in a:
            overall.append(dict(set=key,policy=m,rbsp_bits=int(a[m]),vs_current=int(a['current']-a[m]),
                         vs_e41=int(a['e41']-a[m]),vs_e8p=int(a['e8']-a[m]),nll_over_e8p=n['e8']-n[m],int_over_e8p=v['e8']-v[m]))
        if tag is None:continue
        z=json.loads((root/tag/'verified.json').read_text())+json.loads((root/('mix-'+key)/'verified.json').read_text())
        for name in sorted(set(r['case'] for r in z)):
            rows=sorted([r for r in z if r['case']==name],key=lambda a:a['mode'])
            assert len(rows)==4
            source=(root/'data'/name/'input.bin').read_bytes()
            f=[r for r in frames if r['case']==name]
            B=sums(f,'bits');V=sums(f,'integer');N=sums(f,'nll')
            for m,row in enumerate(rows,1):
                kind=models[m]
                assert row['net']==row['rbsp']+row['epb']-row['signal']
                assert row['orig']==count(source)
                if m!=4:
                    assert row['rbsp']==B['current']-B[kind]
                vcl=row['poc_gains']
                conv.append(dict(set=key,case=name,mode=kind,frames=row['frames'],regular=int(sums(f,'reg')['current']),
                   original=row['orig'],file_bits=len(source)*8,nominal_gain=N['current']-N[kind] if m!=4 else '',
                   integer_gain=V['current']-V[kind] if m!=4 else '',rbsp_gain=row['rbsp'],epb_gain=row['epb'],
                   header_cost=row['signal'],net_gain=row['net'],gain_over_e41=row['net']-rows[0]['net'],
                   gain_over_e8p=row['net']-rows[1]['net'],gain_over_e81=row['net']-rows[2]['net'],
                   vs_current_pct=-100*row['net']/row['orig'],vs_e41_pct=100*(row['bits']/rows[0]['bits']-1),
                   vs_e8p_pct=100*(row['bits']/rows[1]['bits']-1),i_frame_gain=vcl[0],later_gain=sum(vcl[1:]),
                   hash=row['hash'],rec_md5_sha=sha(json.dumps(row['md5']).encode()),rounding_loss=row.get('rounding',''),
                   bound_slack=row.get('gap','')))
                for j,k in enumerate(vcl):
                    details.append(dict(set=key,case=name,mode=kind,poc=j,vcl_gain=k))
            if key=='archive' or key=='main':
                for section,fn in [('intra',lambda i:i==0),('inter',lambda i:i>0)]:
                    p=[r for r in groups if r['case']==name and fn(int(r['i']))]
                    for block in sorted(set(r['group'] for r in p)):
                        v=sums([r for r in p if r['group']==block],'integer')
                        split.append(dict(set=key,case=name,section=section,group=block,e41_gain=v['current']-v['e41'],
                          e8p_over_e41=v['e41']-v['e8'],e81_over_e8p=v['e8']-v['selected']))
    for name,rows in [('banks',overall),('groups',cuts),('costs',conv),('pictures',details),('groups_phase',split)]:dump(out/(name+'.csv'),rows)
    for key in ('main','archive','hold'):
        for kind in models[1:]:
            rows=[r for r in conv if r['set']==key and r['mode']==kind]
            print(key,kind,len(rows),*(sum(r[k] for r in rows) for k in ['original','rbsp_gain','epb_gain','header_cost','net_gain','gain_over_e41','gain_over_e8p']),
                  'wins vs E4/P',*(sum(r[k]>0 for r in rows) for k in ['gain_over_e41','gain_over_e8p']))
        for v in ('e8p_over_e41','e81_over_e8p'):
            p=sorted([(round(x[v]),x['group']) for x in cuts if x['set']==key],reverse=True)
            print(v,p[:6],p[-3:])
if __name__=='__main__':study(*map(Path,sys.argv[1:3]))
