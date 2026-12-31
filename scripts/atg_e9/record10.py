from data10 import *
from combine import inventory
from collections import Counter
import compare456
def screen10():
    compare456.settings.update(coarse=('grid10_main','fee10_',['metadata','mixed','thin','forecast','protected','curve','separate','almost']),
                               stencil=('tap10dev','tap10_',['metadata','range','rangeFocus','pair','pairFocus','pairLite','pairOnly','rangeOnly']))
    for k in ('coarse','stencil'):
        compare456.compute(k)
        for f in (r/'combined'/k).glob(k+'_*.csv'):cp(f,part/k/f.name)
    result=[];grids=[]
    for sc,key,n,p in inventory():
        if sc not in ('main','classB','history','dev32','unseen32','market'):continue
        for fn,dest in [('fee10_s3',grids),('tap10_s3',result)]:
            q=rows(r/fn/key/'nodes.csv')
            full=[v for v in q if v['variant']=='s8']
            assert len(full)==n-1
            for v in sorted({x['variant']for x in q}):
                stack=[x for x in q if x['variant']==v]
                assert len(stack)==n-1 and {int(x['frame']) for x in stack}==set(range(1,n))
                data={k:sum(int(x[k])for x in stack)for k in stack[0]if k not in ('variant','case','frame')}
                nodes=sum(int(x['full'])for x in full)
                assert sum(val for k,val in data.items()if k not in ['ctus','events','charged'])==nodes
                if v not in ['s3','s8']:assert data['full']<=64*data['ctus']
                dest.append(dict(cohort=sc,case=key,frames=n-1,method=v,nodes=nodes,high_ratio=data['full']/nodes,tables_ratio=data['charged']/sum(int(x['charged'])for x in full),**data))
    for k,g in [('coarse',grids),('stencil',result)]:save(part/k/'usage.csv',g)
    for x in result:
        if x['case']=='LB_RaceHorsesC_s32_f32_q22'and x['method']in ('pair','pairLite','metadata','range'):
            print(x['method'],x['full'],x['nodes'],x['high_ratio'],x['tables_ratio'])
    files=[('coarse10',2),('cheap10A',4),('cheap10B',7)]
    valid=[]
    for folder,mode in files:
        selected={int(x['g']):set() for x in rows(r/'table10.csv')}
        for x in rows(r/'table10.csv'):
            if int(x['tier'])==mode:selected[int(x['g'])].add(int(x['term']))
        for g,terms in selected.items():
            records=(r/folder/(str(g)+'.fit')).read_text().splitlines()
            for ln in records:
                vals=list(map(int,ln.split()))
                if vals[1] not in terms:continue
                for idx in vals[3:3+2*vals[2]:2]:
                    if idx<235 or idx>=478:continue
                    k=idx-235
                    bucket='tag'if 74<=k<106 else 'luma'if k in [0,1,12,32,36,44] else 'two' if k in [4,6,19,20,21,22,23,24,34,35,38,39,41,46,47,61]else 'unexpected'
                    assert bucket in {2:['tag'],4:['tag','luma'],7:['tag','luma','two']}[mode]
                    valid.append(dict(tier=mode,group=g,term=vals[1],attribute=k,bucket=bucket))
    save(part/'fields.csv',valid)
    cp(r/'table10.csv',part/'table10.csv')
def records():
    ident=json.loads((outD/'part4/catalog.json').read_text())
    ident.update(S10=app_info('S10'),active_inputs=1372,frozen=sha(r/'freeze10.json'),versions={'s3_synth':8,'s8_fused_hi':12,'s9_pressure':14,'s9_adaptive':16,**{nm:v for nm,loc,v in actual10.versions}},
                 implementation={n:sha(t/n)for n in ['low10.cpp','learn10b.cpp','price10.cpp','price10b.cpp','make10.py','compact10.inc','actual10.py','spot10.py','gates10.py','time10.py','stage10.py','data10.py','record10.py']},
                 training=['fit','transfer'],screen=['main','classB','history','dev32'],source_scope='fixed-path')
    assert app_info('S8')==ident['S8']and app_info('S9')==ident['S9']
    write(part/'catalog.json',json.dumps(ident,indent=2))
    cp(r/'freeze10.json',part/'freeze.json')
    for f in (r/'report10').glob('s10_*.csv'):cp(f,part/f.name)
    cp(r/'gates10.csv',part/'gates10.csv')
    assert len(rows(part/'gates10.csv'))==194
    save(part/'market.csv',[x for x in rows(r/'bound10/points.csv')if x['scope']=='market'])
    print('verified',recheck(part,'s10'))
    profiles={'Current':'Current','E85-M':'E85-M','S8-12':'s8_fused_hi','S9-14':'s9_pressure'}
    profiles.update({'S10-'+str(v):nm for nm,loc,v in actual10.versions})
    known={(x['case'],x['name']):x for x in rows(r/'bound10/bits.csv')}
    for name in ['pilot10','long10']:
        a=r/'clocks'/name
        check_clock(a)
        for x in rows(a/'all.csv'):
            k=x['method']
            assert known[x['case'],profiles[k]]['sha256']==x['stream']
            assert x['program']==(ident['reference']if k=='Current'else ident['M'] if k=='E85-M'else ident[k.split('-')[0]]['apps']['DecoderApp'])
        for f in ['all.csv','points.csv','means.csv','meta.json']:cp(a/f,part/name/f)
    notes=[]
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    for name in ['s10_pair','s10_pairLite']:
        folder=r/'smoke10'/key/name
        z=json.loads((folder/'verified.json').read_text())
        assert z['exact']and z['checked']==3 and z['input']==known[key,name]['sha256']==sha(folder/'stream.bin')
        assert z['output']==sha(folder/'rec.yuv')==sha(folder/'encoder.yuv')==sha(r/'smoke2'/key/'S2-med/rec.yuv')
        assert z['encoder']==ident['S10']['apps']['EncoderApp'] and z['decoder']==ident['S10']['apps']['DecoderApp']
        del z['sec'],z['seconds']
        y,u,v=z.pop('psnr')
        notes.append(dict(algorithm=name,**z,psnr_y_db=y,psnr_u_db=u,psnr_v_db=v))
    save(part/'native.csv',notes)
    artifacts=[]
    for line in (r/'QA/S9/proof.txt').read_text().splitlines():
        h,n=line.split('  ');assert h==sha(r/'QA/S9/HHI'/n)
        artifacts.append(dict(file=Path(n).name,sha256=h))
    assert len(artifacts)==17 and len({x['sha256']for x in artifacts if x['file'].endswith('.yuv')})==1
    for line in (r/'release/SHA256SUMS-S9').read_text().splitlines():
        h,n=line.split('  ');assert sha(r/'release'/n)==h;artifacts.append(dict(file=n,sha256=h))
    save(part/'build_S9.csv',artifacts)
if __name__=='__main__':
    screen10()
    records()
