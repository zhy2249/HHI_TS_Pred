"""Read-only audit of the packaged S9 checkpoint. Never starts either codec."""
from pathlib import Path
import json,sys,csv,math,hashlib,re,statistics as st
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'scripts/atg_e85'),str(root/'scripts/atg_e81'),str(root/'scripts')]
from rates import curve,BD,self_test,rows
from remux import signal,count
from streams import nal,typ
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def near(a,b):assert math.isclose(float(a),float(b),abs_tol=1.e-8),(a,b)
d=root/'docs/experiments/results/atg_e9_20261217/part4'
def rates(path,stem):
    a=rows(path/(stem+'_points.csv'));y=rows(path/(stem+'_curves.csv'));z=rows(path/(stem+'_qp.csv'))
    assert len(z)==4*len(y)
    for tag in sorted({v['scope']for v in a}):
        p={(v['title'],v['name'],int(v['qp'])):v for v in a if v['scope']==tag}
        assert len(p)==sum(1 for v in a if v['scope']==tag)
        for (title,method,q),v in p.items():
            cur=p[title,'Current',q]
            assert cur['bits']==v['current_bits']
            for ch in 'yuv':near(v['psnr_'+ch+'_db'],cur['psnr_'+ch+'_db'])
            near(float(v['rate_kbps'])*int(cur['bits']),float(cur['rate_kbps'])*int(v['bits']))
        for v in y+z:
            if v['scope']!=tag:continue
            result=curve(p,v['title'],v['reference'],v['method'],int(v['replaced']) if 'replaced'in v else None)
            assert result['gap']<1.e-8
            for k in BD:near(v[k],result[k])
        for key,sub in [('means',y),('class',y),('qp_means',z)]:
            for m in rows(path/(stem+'_'+key+'.csv')):
                if m['scope']!=tag:continue
                pick=[v for v in sub if all(m[k]==v[k]for k in ('method','reference','scope','category','replaced')if k in m)]
                assert len(pick)==int(m['sequences'])
                for k in BD:near(m[k],st.mean(float(v[k])for v in pick))
    print(stem,len(a),'points',len(y),'curves',len(z),'substitutions')
def clocks():
    for stage in ('pilot9','long9'):
        path=d/stage;meta=json.loads((path/'meta.json').read_text())
        a=rows(path/'all.csv');n=meta['repeats'];totals={}
        assert meta['cpu']==[10] and len(meta['cases'])==4 and n==len(meta['programs'])and len(a)==4*n*n
        for m,h in meta['programs'].items():
            totals[m]=0.
            for case in meta['cases']:
                v=[x for x in a if x['case']==case and x['method']==m]
                assert len(v)==n and {int(x['pos'])for x in v}==set(range(n))and {int(x['cycle'])for x in v}==set(range(n))
                assert all(x['program']==h and int(x['md5'])==int(case.split('_f')[-1].split('_q')[0]) for x in v)
                totals[m]+=st.median(float(x['cpu'])for x in v)
        for z in rows(path/'means.csv'):
            near(z['seconds'],totals[z['method']]);near(z['pct_Current'],100*totals[z['method']]/totals['Current'])
        print(stage,len(a),'paired records')
def sps(data):
    unit,=[s for _,s in nal(data) if typ(s)==17]
    return unit
def inputs():
    ids=json.loads((d/'catalog.json').read_text())
    assert sha(root/'E9-SHA256SUMS')==ids['S9']['source']
    for line in (root/'E9-SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1);assert sha(root/name)==h,name
    assert len(rows(d/'gates9.csv'))==154
    data=rows(d/'s9_points.csv')+rows(d/'market.csv')
    modes={'Current':0,'E85-M':0xe855,'s3_synth':0xe918,'s8_joint':0xe91a,'s8_fused':0xe91b,'s8_fused_hi':0xe91c,'s9_pressure':0xe91e,'s9_early':0xe91f,'s9_adaptive':0xe920,'s9_node64':0xe921}
    valid={(v['case'],v['name']):v for v in data if v['name']in modes}
    assert len(valid)==450
    mapped=rows(d/'s9_verification.csv')
    assert len(mapped)==180
    for m in ('s9_pressure','s9_early','s9_adaptive','s9_node64'):
        sample=[v for v in mapped if v['algorithm']==m]
        assert len(sample)==45 and sum(int(v['checked'])for v in sample)==947
        assert all(v['decoder']==ids['S9']['apps']['DecoderApp'] and v['output']==v['cur_sha'] and v['input']==valid[v['case'],m]['sha256'] for v in sample)
    media=root.parent/'E9-S9-streams'
    if media.is_dir():
        for (case,k),record in valid.items():
            p=media/case/(k+'.bin')
            assert sha(p)==record['sha256'] and count(p.read_bytes())==int(record['bits']) and p.stat().st_size*8==int(record['file_bits'])
            if k!='Current':assert sps(p.read_bytes())==sps(signal((media/case/'Current.bin').read_bytes(),modes[k]))
        print('450 bitstreams and SPS checked')
def verify_native():
    trial=rows(d/'native.csv')
    assert len(trial)==2
    programs=json.loads((d/'catalog.json').read_text())['S9']['apps']
    verified=rows(d/'s9_verification.csv')
    all_points=rows(d/'s9_points.csv')
    for v in trial:
        found,=[x for x in verified if x['algorithm']==v['algorithm'] and x['case']==v['case']]
        pt,=[x for x in all_points if x['name']==v['algorithm'] and x['case']==v['case']]
        assert found['input']==v['input']==pt['sha256'] and v['output']==found['cur_sha'] and v['exact']=='True'
        assert v['decoder']==programs['DecoderApp'] and v['encoder']==programs['EncoderApp']
        assert pt['bits']==v['bits'] and int(pt['file_bits'])==8*int(v['bytes'])
    for stage in ['pilot9','long9']:
        for x in rows(d/stage/'all.csv'):
            tag={'S3-8':'s3_synth','S9-14':'s9_pressure','S9-16':'s9_adaptive','S8-12':'s8_fused_hi'}.get(x['method'],x['method'])
            found,=[v for v in all_points if v['case']==x['case']and v['name']==tag]
            assert found['sha256']==x['stream']
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test();inputs();clocks();rates(d,'s9');verify_native()
    for k in ['budget','node']:
        p=d/k
        x=rows(p/(k+'_points.csv'))
        for m in rows(p/(k+'_means.csv')):
            a={(v['title'],v['name'],int(v['qp'])):v for v in x if v['scope']==m['scope']}
            result=[curve(a,t,m['reference'],m['method']) for t in sorted({j[0]for j in a})]
            assert sum(v['bd_611_pct']<0 for v in result)==int(m['wins']) and len(result)==int(m['sequences'])
            for col in BD:near(m[col],st.mean(z[col]for z in result))
    old=rows(d/'compat9.csv')
    assert len(old)==180 and sum(int(x['checked'])for x in old)==3788
    for x in rows(d/'node/checked.csv'):
        assert int(x['expensive'])<=int(x['ctus'])*(32 if x['mode']=='early' else 64)
    finite=rows(d/'node/interval.csv')
    bound=7.+math.log2(510./64.)
    assert len(finite)==3788
    for x in finite:
        v=float(x['payload_delta'])-float(x['interval_delta'])
        assert abs(v)<bound+1.e-8
        near(v,x['loss_difference'])
    example=[]
    for q in (255,511):
        value=510
        n=0;cost=0.
        for _ in range(3):
            lp=1+(value*min(q,511-q)//512)
            u=lp if q>=256 else value-lp
            k=min(6,9-u.bit_length())if q>=256 else int(u<256)
            cost+=math.log2(value/u);n+=k;value=u<<k
        n+=5;cost+=5.
        example.append((n//8+2)*8-cost)
    near(max(example)-min(example),bound)
    for v in rows(d/'encode/means.csv'):
        pts=[x for x in rows(d/'encode/all.csv') if x['method']==v['method']]
        assert len(pts)==2 and pts[0]['stream']==pts[1]['stream']
        near(st.mean(float(x['cpu_sec'])for x in pts),v['mean_sec'])
    print('E9-S9 release verified')
