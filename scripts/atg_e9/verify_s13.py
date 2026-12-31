"""Read-only audit of the packaged S13R1 checkpoint. Never starts either codec."""
from pathlib import Path
import json,sys,csv,math,hashlib,re,statistics as st
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'scripts/atg_e85'),str(root/'scripts/atg_e81'),str(root/'scripts')]
from rates import curve,BD,self_test,rows
from remux import signal,count
from streams import nal,typ
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def near(a,b):assert math.isclose(float(a),float(b),abs_tol=1.e-8),(a,b)
d=root/'docs/experiments/results/atg_e9_20261217/part7'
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
        for key,sub in ([('means',y),('class',y)] if stem=='s13' else [('means',y)]):
            for m in rows(path/(stem+'_'+key+'.csv')):
                if m['scope']!=tag:continue
                pick=[v for v in sub if all(m[k]==v[k]for k in ('method','reference','scope','category','replaced')if k in m)]
                assert len(pick)==int(m['sequences'])
                for k in BD:near(m[k],st.mean(float(v[k])for v in pick))
    print(stem,len(a),'points',len(y),'curves',len(z),'substitutions')
def clocks():
    for stage in ('pilot13','long13','ritual13','integer'):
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
    assert sha(root/'E9-SHA256SUMS')==ids['S13R1']['source']
    for line in (root/'E9-SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1);assert sha(root/name)==h,name
    assert len(rows(d/'gates.csv'))==238
    data=rows(d/'s13_points.csv')+rows(d/'s13_market.csv')
    modes={'Current':0,'E85-M':0xe855,'s8_fused_hi':0xe91c,'s10_pair':0xe922,'s10_pairLite':0xe924,'s13_high':0xe926,'s13_high_intra':0xe927,'s13_lite':0xe928,'s13_full':0xe929}
    valid={(v['case'],v['name']):v for v in data if v['name']in modes}
    assert len(valid)==549
    mapped=rows(d/'checks.csv')
    assert len(mapped)==280
    for m in ('s13_high','s13_high_intra','s13_lite','s13_full'):
        sample=[v for v in mapped if v['algorithm']==m]
        assert len(sample)==61 and sum(int(v['checked'])for v in sample)==1131
        assert all(v['decoder']==ids['S13R1']['apps']['DecoderApp'] and v['output']==v['cur_sha'] and v['input']==valid[v['case'],m]['sha256'] for v in sample)
    media=root.parent/'E9-S13R1-streams'
    if media.is_dir():
        for (case,k),record in valid.items():
            p=media/case/(k+'.bin')
            assert sha(p)==record['sha256'] and count(p.read_bytes())==int(record['bits']) and p.stat().st_size*8==int(record['file_bits'])
            if k!='Current':assert sps(p.read_bytes())==sps(signal((media/case/'Current.bin').read_bytes(),modes[k]))
        print('549 bitstreams and SPS checked')
def verify_native():
    trial=rows(d/'native.csv')
    assert len(trial)==2
    programs=json.loads((d/'catalog.json').read_text())['S13R1']['apps']
    verified=rows(d/'checks.csv')
    all_points=rows(d/'s13_points.csv')
    for v in trial:
        found,=[x for x in verified if x['algorithm']==v['name'] and x['case']==v['case']]
        pt,=[x for x in all_points if x['name']==v['name'] and x['case']==v['case']]
        assert found['input']==v['input']==pt['sha256'] and v['output']==found['cur_sha'] and v['exact']=='True'
        assert v['decoder']==programs['DecoderApp'] and v['encoder']==programs['EncoderApp']
        assert pt['bits']==v['bits'] and int(pt['file_bits'])==8*int(v['bytes'])
    for stage in ['pilot13','long13','ritual13','integer']:
        for x in rows(d/stage/'all.csv'):
            tag={'S8-12':'s8_fused_hi','S10-20':'s10_pairLite','S13-22':'s13_high','S13-24':'s13_lite','ref':'s13_high','product':'s13_high'}.get(x['method'],x['method'])
            found,=[v for v in all_points if v['case']==x['case']and v['name']==tag]
            assert found['sha256']==x['stream']
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test();inputs();clocks();rates(d,'s13');verify_native()
    for k in ['generic','geometry','selective']:rates(d/k,k)
    impl=json.loads((d/'integer/identity.json').read_text())
    for name,path in [('product','optional/equivalence/Atg9Spectrum.h'),('ref','source/Lib/CommonLib/Atg9Spectrum.h')]:
        assert sha(root/path)==impl[name]['source']
    proofs=rows(d/'integer/proofs.csv')
    latest={(x['case'],x['profile']):x for x in rows(d/'checks.csv')}
    assert len(proofs)==106 and sum(int(x['checked'])for x in proofs)==1750
    for x in proofs:
        target=latest[x['case'],x['profile']]
        assert x['decoder']==impl[x['layout']]['bin']
        assert x['input']==target['input'] and x['output']==target['cur_sha']and x['checked']==target['frames']
    assert sum(sum(int(row[k])for k in ('I_sig','I_level','B_sig','B_level'))for row in rows(d/'check13.csv'))==17480832
    for x in rows(d/'s13_pieces.csv'):
        assert int(x['bits'])-int(x['ref_bits'])==int(x['delta_bits'])==int(x['idr_delta'])+int(x['after_idr_delta'])
        if x['method'] in ('s13_high_intra','s13_lite'):
            assert int(x['unchanged_trailing'])==int(x['frames'])-1 and int(x['after_idr_delta'])==0
    print('E9-S13R1 release verified')
