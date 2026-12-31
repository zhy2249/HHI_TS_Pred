"""Derived tables for S9. Keep dev-only accounting separate from native profiles."""
from data9 import *
from combine import inventory
from collections import Counter
import compare456
def screens():
    extra={'budget':('budget9_main','cost9_',['only_tables','only_nodes','hard','guard','room','coarse','density','tags']),
           'node':('node9dev','node9_',['node64','node24','small','pressure','early','earlyTag','adaptive','reserve','tags'])}
    compare456.settings.update(extra)
    for k in extra:
        compare456.compute(k)
        for f in (r/'combined'/k).glob(k+'_*.csv'):cp(f,part/k/f.name)
    import numpy as np
    charges=[];visits=[];summary=[]
    for tag,key,n,p in inventory():
        if tag not in ('main','classB','history','dev32','unseen32','market'):continue
        frame_count=n-1
        x=np.fromfile(r/'land6'/key/'nodes.bin','<u4').reshape(-1,64)
        gross=Counter()
        for i in range(1,n):
            h=x[(x[:,0]==i+1)&(x[:,2]==1)]
            assert not np.any(h[:,7]),key
            cells=(h[:,3]>>7)+((h[:,4]>>7)<<16)
            assert len(np.unique(cells))==1+np.count_nonzero(cells[:-1]!=cells[1:]),key
            ctus=0;vis=0;small=0;issued=0;prior=0;prev=-1
            counter=Counter()
            for row,address in zip(h,cells):
                if address!=prev:
                    prev=address;prior=small;small=vis=issued=0;ctus+=1
                big=int(row[5])*int(row[6])>=256
                regular=vis<64 and small<24
                coarse=vis<16 or big
                full=coarse and issued<32
                counter['node64']+=vis<64
                counter['pressure']+=regular
                counter['early']+=full
                counter['adaptive']+=regular and (prior<48 or coarse)
                vis+=1;small+=not big;issued+=full
            assert counter['early']<=32*ctus and all(z<=64*ctus for z in counter.values())
            gross.update(counter);gross.update(ctus=ctus,full=len(h))
        panels=rows(r/'node9_s3'/key/'nodes.csv')
        timing=rows(r/'cost9_s3'/key/'usage.csv')
        for rec,dst in [(panels,visits),(timing,charges)]:
            for mode in sorted({a['variant']for a in rec}):
                sample=[v for v in rec if v['variant']==mode]
                assert len(sample)==frame_count and {int(v['frame'])for v in sample}==set(range(1,n))
                summed={k:sum(int(v[k])for v in sample)for k in rec[0]if k not in ('case','frame','variant')}
                dst.append(dict(cohort=tag,case=key,frames=frame_count,method=mode,**summed))
        control=next(z for z in visits if z['case']==key and z['method']=='s8')
        assert control['full']<=gross['full']and control['ctus']<=gross['ctus']
        for mode in ['node64','early','pressure','adaptive']:
            z=next(v for v in visits if v['case']==key and v['method']==mode)
            assert z['full']<=gross[mode] and gross[mode]-z['full']<=gross['full']-control['full']
            summary.append(dict(cohort=tag,case=key,mode=mode,frames=frame_count,ctus=gross['ctus'],nodes=gross['full'],expensive=gross[mode],
                                tail_nodes=gross['full']-control['full'],fraction=gross[mode]/gross['full'],billed=z['charged'],cap_high=control['charged'],
                                bill_fraction=z['charged']/control['charged']))
    save(part/'budget/charges.csv',charges)
    save(part/'node/visits.csv',visits)
    save(part/'node/checked.csv',summary)
    for v in summary:
        if v['case']=='LB_RaceHorsesC_s32_f32_q22':print(v['mode'],v['fraction'],v['bill_fraction'])
    print('unvisited tail',sum(x['tail_nodes']for x in summary)//4)
def package():
    prevD=outD/'part3'
    ident=json.loads((prevD/'catalog.json').read_text())
    ident.update(S9=app_info('S9'),active_inputs=1371,frozen=sha(r/'freeze9.json'),versions={'s3_synth':8,'s8_joint':10,'s8_fused':11,'s8_fused_hi':12,**{nm:v for nm,loc,v in actual9b.versions}},
                 implementation={n:sha(t/n)for n in ['rates9c.cpp','node9.cpp','native9b.py','actual9b.py','spot9.py','gates9.py','time9.py','stage9.py','data9.py','record9b.py']},
                 training=['fit','transfer'],screen=['main','classB','history','dev32'],source_scope='fixed-path')
    assert app_info('S3')==ident['S3']and app_info('S8')==ident['S8']
    write(part/'catalog.json',json.dumps(ident,indent=2))
    cp(r/'freeze9.json',part/'freeze.json')
    for f in (r/'report9').glob('s9_*.csv'):cp(f,part/f.name)
    cp(r/'gates9.csv',part/'gates9.csv')
    cp(r/'compat9/old.csv',part/'compat9.csv')
    assert len(rows(part/'gates9.csv'))==154
    ctrl={(x['case'],x['algorithm']):x for x in rows(prevD/'s8_verification.csv')}
    old=rows(part/'compat9.csv')
    assert len(old)==len(ctrl)==180
    assert sum(int(x['checked'])for x in old)==3788
    for x in old:
        y=ctrl[x['case'],x['name']]
        assert x['input']==y['input']and x['checked']==y['frames']and x['output']==y['cur_sha']
        assert x['decoder']==ident['S9']['apps']['DecoderApp']
    save(part/'market.csv',[x for x in rows(r/'bound9/points.csv')if x['scope']=='market'])
    print('verified',recheck(part,'s9'))
    profiles={'Current':'Current','E85-M':'E85-M','S3-8':'s3_synth','S8-12':'s8_fused_hi'}
    profiles.update({'S9-'+str(v):nm for nm,loc,v in actual9b.versions})
    known={(x['case'],x['name']):x for x in rows(r/'bound9/bits.csv')}
    for name in ['pilot9','long9']:
        a=r/'clocks'/name
        check_clock(a)
        for x in rows(a/'all.csv'):
            k=x['method']
            assert known[x['case'],profiles[k]]['sha256']==x['stream']
            assert x['program']==(ident['reference']if k=='Current'else ident['M'] if k=='E85-M'else ident[k.split('-')[0]]['apps']['DecoderApp'])
        for f in ['all.csv','points.csv','means.csv','meta.json']:cp(a/f,part/name/f)
    notes=[]
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    for name in ['s9_pressure','s9_adaptive']:
        folder=r/'smoke9'/key/name
        z=json.loads((folder/'verified.json').read_text())
        assert z['exact']and z['checked']==3 and z['input']==known[key,name]['sha256']==sha(folder/'stream.bin')
        assert z['output']==sha(folder/'rec.yuv')==sha(folder/'encoder.yuv')==sha(r/'smoke2'/key/'S2-med/rec.yuv')
        assert z['encoder']==ident['S9']['apps']['EncoderApp'] and z['decoder']==ident['S9']['apps']['DecoderApp']
        del z['sec'],z['seconds']
        y,u,v=z.pop('psnr')
        notes.append(dict(algorithm=name,**z,psnr_y_db=y,psnr_u_db=u,psnr_v_db=v))
    save(part/'native.csv',notes)
    artifacts=[]
    for line in (r/'QA/S8/proof.txt').read_text().splitlines():
        h,n=line.split('  ');assert h==sha(r/'QA/S8/HHI'/n)
        artifacts.append(dict(file=Path(n).name,sha256=h))
    assert len(artifacts)==16 and len({x['sha256']for x in artifacts if x['file'].endswith('.yuv')})==1
    for line in (r/'release/SHA256SUMS-S8').read_text().splitlines():
        h,n=line.split('  ');assert sha(r/'release'/n)==h;artifacts.append(dict(file=n,sha256=h))
    save(part/'build_S8.csv',artifacts)
if __name__=='__main__':
    screens()
    package()
