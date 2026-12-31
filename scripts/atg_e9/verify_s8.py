"""Read-only audit of the packaged S8 checkpoint. Never starts either codec."""
from pathlib import Path
import json,sys,csv,math,hashlib,re,statistics as st
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'scripts/atg_e85'),str(root/'scripts/atg_e81'),str(root/'scripts')]
from rates import curve,BD,self_test,rows
from remux import signal,count
from streams import nal,typ
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def near(a,b):assert math.isclose(float(a),float(b),abs_tol=1.e-8),(a,b)
d=root/'docs/experiments/results/atg_e9_20261217/part3'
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
    for stage in ('pilot8','long8'):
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
    assert sha(root/'E9-SHA256SUMS')==ids['S8']['source']
    for line in (root/'E9-SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1);assert sha(root/name)==h,name
    assert len(rows(d/'gates8.csv'))==118
    data=rows(d/'s8_points.csv')+rows(d/'market.csv')
    modes={'Current':0,'E85-M':0xe855,'s2_med':0xe916,'s3_synth':0xe918,'s3_rich':0xe919,'s8_joint':0xe91a,'s8_fused':0xe91b,'s8_fused_hi':0xe91c,'s8_leaf':0xe91d}
    valid={(v['case'],v['name']):v for v in data if v['name']in modes}
    assert len(valid)==405
    mapped=rows(d/'s8_verification.csv')
    assert len(mapped)==180
    for m in ('s8_joint','s8_fused','s8_fused_hi','s8_leaf'):
        sample=[v for v in mapped if v['algorithm']==m]
        assert len(sample)==45 and sum(int(v['checked'])for v in sample)==947
        assert all(v['decoder']==ids['S8']['apps']['DecoderApp'] and v['output']==v['cur_sha'] and v['input']==valid[v['case'],m]['sha256'] for v in sample)
    media=root.parent/'E9-S8-streams'
    if media.is_dir():
        for (case,k),record in valid.items():
            p=media/case/(k+'.bin')
            assert sha(p)==record['sha256'] and count(p.read_bytes())==int(record['bits']) and p.stat().st_size*8==int(record['file_bits'])
            if k!='Current':assert sps(p.read_bytes())==sps(signal((media/case/'Current.bin').read_bytes(),modes[k]))
        print('405 bitstreams and SPS checked')
def verify_native():
    trial=rows(d/'native.csv')
    assert len(trial)==2
    programs=json.loads((d/'catalog.json').read_text())['S8']['apps']
    verified=rows(d/'s8_verification.csv')
    all_points=rows(d/'s8_points.csv')
    for v in trial:
        found,=[x for x in verified if x['algorithm']==v['algorithm'] and x['case']==v['case']]
        pt,=[x for x in all_points if x['name']==v['algorithm'] and x['case']==v['case']]
        assert found['input']==v['input']==pt['sha256'] and v['output']==found['cur_sha'] and v['exact']=='True'
        assert v['decoder']==programs['DecoderApp'] and v['encoder']==programs['EncoderApp']
        assert pt['bits']==v['bits'] and int(pt['file_bits'])==8*int(v['bytes'])
    for stage in ['pilot8','long8']:
        for x in rows(d/stage/'all.csv'):
            tag={'S3-8':'s3_synth','S8-10':'s8_joint','S8-11':'s8_fused','S8-12':'s8_fused_hi'}.get(x['method'],x['method'])
            found,=[v for v in all_points if v['case']==x['case']and v['name']==tag]
            assert found['sha256']==x['stream']
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test();inputs();clocks();rates(d,'s8');verify_native()
    for k in ['score','warp','tree','frequency','union']:
        p=d/k
        x=rows(p/(k+'_points.csv'))
        for m in rows(p/(k+'_means.csv')):
            a={(v['title'],v['name'],int(v['qp'])):v for v in x if v['scope']==m['scope']}
            result=[curve(a,t,m['reference'],m['method']) for t in sorted({j[0]for j in a})]
            assert sum(v['bd_611_pct']<0 for v in result)==int(m['wins']) and len(result)==int(m['sequences'])
            for col in BD:near(m[col],st.mean(z[col]for z in result))
    print('E9-S8 release verified')
