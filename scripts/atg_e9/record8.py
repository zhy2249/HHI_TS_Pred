"""Turn the predeclared S4-S8 experiments into a replayable, small lookup ledger."""
from data8 import *
import compare456
from combine import inventory
def screen():
    compare456.settings.update(frequency=('frequency7','surv_',['tail_only','depth','occupancy','shape','coupled','replace','all_raw']),
                               union=('unified8','u8_',['joint','joint_hi','average','independent','fused','fused_hi','gated','gated_hi']))
    for k in compare456.settings:
        compare456.compute(k)
        for f in (r/'combined'/k).glob(k+'_*.csv'):cp(f,part/k/f.name)
    for k in ['compare5_fit.csv','compare5_main.csv','compare6_fit.csv','compare6_main.csv','survival12.csv','survival13.csv']:
        cp(r/k,part/'diagnostic'/k)
    # Keep conditional counts, not event traces.
    import numpy as np
    sizes=Counter();ones=Counter()
    for sc,k,n,p in inventory():
        if sc not in ('fit','transfer'):continue
        x=np.fromfile(r/'rich'/k/'13.u16',dtype='<u2').reshape(-1,237)
        for pos in range(1,8):
            subset=x[x[:,56]==pos,236]
            sizes[pos]+=len(subset)
            ones[pos]+=int(subset.sum())
    assert sum(sizes.values())==2204763
    save(part/'diagnostic/risk.csv',[dict(k=k,n=sizes[k],ones=ones[k],continue_pct=100*ones[k]/sizes[k])for k in sorted(sizes)])
    agg=Counter()
    for sc,k,n,p in inventory():
        if sc not in ['history','dev32']:continue
        a=rows(r/'reg_s3'/k/'contrib.csv');b=rows(r/'tree_s3'/k/'contrib.csv');c=rows(r/'u8_s3'/k/'contrib.csv')
        assert len(a)==len(b)==len(c)==n*20
        for x,y,z in zip(a,b,c):
            assert x['group']==y['group']==z['group']and x['n']==y['n']==z['n'] and x['i']==y['i']==z['i']
            for col in ('s3',):
                proof_same(x[col],y[col]);proof_same(x[col],z[col])
            if x['i']=='0':continue
            for name,record in [('n',x),('s3',x),('warp',x),('leaf',y),('joint',z),('fused',z),('fused_hi',z)]:
                agg[x['group'],name]+=float(record[name])
    save(part/'diagnostic/prices.csv',[dict(group=g,**{h:agg[g,h]for h in ['n','s3','warp','leaf','joint','fused','fused_hi']})for g in sorted({key[0]for key in agg})])
def registry():
    ident=json.loads((outD/'part2/catalog.json').read_text())
    ident.update(S8=app_info('S8'),active_inputs=1371,frozen=sha(r/'freeze8.json'),versions={'s2_med':6,'s3_synth':8,'s3_rich':9,**{nm:v for nm,loc,v in actual8.versions}},
                 implementation={n:sha(t/n) for n in ['score4.hpp','tilt4.cpp','land5.hpp','warp5.inc','motion5.cpp','learn5.cpp','tag6.inc','land6.hpp','learn6.cpp','leaf6.cpp','survival7.hpp','survival7.cpp','learn8.cpp','union8run.cpp','emit8.py','native8.py','actual8.py','test_native8.py','data8.py','time8.py','clocks.py','compare456.py','record8.py']},
                 training=['fit','transfer'],screen=['main','classB','history','dev32'],source_scope='fixed-path')
    assert app_info('S3')==ident['S3']and app_info('S2')==ident['S2']
    write(part/'catalog.json',json.dumps(ident,indent=2))
    cp(r/'freeze8.json',part/'freeze.json')
    for f in (r/'report8').glob('s8_*.csv'):cp(f,part/f.name)
    for f in ('gates8.csv','table8.csv'):cp(r/f,part/f)
    assert len(rows(part/'gates8.csv'))==118
    assert len(rows(part/'s8_verification.csv'))==180
    save(part/'market.csv',[x for x in rows(r/'bound8/points.csv')if x['scope']=='market'])
    print('verified',recheck(part,'s8'))
    profiles={'Current':'Current','E85-M':'E85-M','S3-8':'s3_synth'}
    profiles.update({'S8-'+str(v):nm for nm,loc,v in actual8.versions})
    known={(x['case'],x['name']):x for x in rows(r/'bound8/bits.csv')}
    for name in ['pilot8','long8']:
        a=r/'clocks'/name
        check_clock(a)
        for x in rows(a/'all.csv'):
            k=x['method']
            assert known[x['case'],profiles[k]]['sha256']==x['stream']
            assert x['program']==(ident['reference']if k=='Current'else ident['M'] if k=='E85-M'else ident[k.split('-')[0]]['apps']['DecoderApp'])
        for f in ['all.csv','points.csv','means.csv','meta.json']:cp(a/f,part/name/f)
    notes=[]
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    for name in ['s8_joint','s8_fused_hi']:
        folder=r/'smoke8'/key/name
        z=json.loads((folder/'verified.json').read_text())
        assert z['exact']and z['checked']==3 and z['input']==known[key,name]['sha256']==sha(folder/'stream.bin')
        assert z['output']==sha(folder/'rec.yuv')==sha(folder/'encoder.yuv')==sha(r/'smoke2'/key/'S2-med/rec.yuv')
        assert z['encoder']==ident['S8']['apps']['EncoderApp'] and z['decoder']==ident['S8']['apps']['DecoderApp']
        del z['sec'],z['seconds']
        y,u,v=z.pop('psnr')
        notes.append(dict(algorithm=name,**z,psnr_y_db=y,psnr_u_db=u,psnr_v_db=v))
    save(part/'native.csv',notes)
    artifacts=[]
    for line in (r/'QA/S3/proof.txt').read_text().splitlines():
        h,n=line.split('  ');assert h==sha(r/'QA/S3/HHI'/n)
        artifacts.append(dict(file=Path(n).name,sha256=h))
    assert len(artifacts)==13 and len({x['sha256']for x in artifacts if x['file'].endswith('.yuv')})==1
    for line in (r/'release/SHA256SUMS-S3').read_text().splitlines():
        h,n=line.split('  ');assert sha(r/'release'/n)==h;artifacts.append(dict(file=n,sha256=h))
    save(part/'build_S3.csv',artifacts)
if __name__=='__main__':
    screen()
    registry()
