"""Read-only audit of the packaged S14 checkpoint. Never starts either codec."""
from pathlib import Path
import json,sys,csv,math,hashlib,re,statistics as st
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'scripts/atg_e85'),str(root/'scripts/atg_e81'),str(root/'scripts')]
from rates import curve,BD,self_test,rows
from remux import signal,count
from streams import nal,typ
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def near(a,b):assert math.isclose(float(a),float(b),abs_tol=1.e-8),(a,b)
d=root/'docs/experiments/results/atg_e9_20261217/part8'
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
        for key,sub in ([('means',y),('class',y)] if stem=='s14' else [('means',y)]):
            for m in rows(path/(stem+'_'+key+'.csv')):
                if m['scope']!=tag:continue
                pick=[v for v in sub if all(m[k]==v[k]for k in ('method','reference','scope','category','replaced')if k in m)]
                assert len(pick)==int(m['sequences'])
                for k in BD:near(m[k],st.mean(float(v[k])for v in pick))
    print(stem,len(a),'points',len(y),'curves',len(z),'substitutions')
def clocks():
    for stage in ('pilot14','long14','ritual14','plus14'):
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
    assert sha(root/'E9-SHA256SUMS')==ids['S14']['source']
    for line in (root/'E9-SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1);assert sha(root/name)==h,name
    assert len(rows(d/'gates.csv'))==298
    data=rows(d/'s14_points.csv')+rows(d/'s14_market.csv')
    modes={'Current': 0, 'E85-M': 59477, 's8_fused_hi': 59676, 's10_pairLite': 59684, 's13_high': 59686, 's13_lite': 59688, 's14_merge': 59690, 's14_both': 59691, 's14_plain': 59692, 's14_delta': 59693, 's14_peak': 59694}
    valid={(v['case'],v['name']):v for v in data if v['name']in modes}
    assert len(valid)==671
    mapped=rows(d/'checks.csv')
    assert len(mapped)==305
    for m in ('s14_merge', 's14_both', 's14_plain', 's14_delta', 's14_peak'):
        sample=[v for v in mapped if v['algorithm']==m]
        assert len(sample)==61 and sum(int(v['checked'])for v in sample)==1131
        assert all(v['decoder']==ids['S14']['apps']['DecoderApp'] and v['output']==v['cur_sha'] and v['input']==valid[v['case'],m]['sha256'] for v in sample)
    media=root.parent/'E9-S14-streams'
    if media.is_dir():
        for (case,k),record in valid.items():
            p=media/case/(k+'.bin')
            assert sha(p)==record['sha256'] and count(p.read_bytes())==int(record['bits']) and p.stat().st_size*8==int(record['file_bits'])
            if k!='Current':assert sps(p.read_bytes())==sps(signal((media/case/'Current.bin').read_bytes(),modes[k]))
        print('671 bitstreams and SPS checked')
def verify_native():
    trial=rows(d/'native.csv')
    assert len(trial)==2
    programs=json.loads((d/'catalog.json').read_text())['S14']['apps']
    verified=rows(d/'checks.csv')
    all_points=rows(d/'s14_points.csv')
    for v in trial:
        found,=[x for x in verified if x['algorithm']==v['name'] and x['case']==v['case']]
        pt,=[x for x in all_points if x['name']==v['name'] and x['case']==v['case']]
        assert found['input']==v['input']==pt['sha256'] and v['output']==found['cur_sha'] and v['exact']=='True'
        assert v['decoder']==programs['DecoderApp'] and v['encoder']==programs['EncoderApp']
        assert pt['bits']==v['bits'] and int(pt['file_bits'])==8*int(v['bytes'])
    for stage in ['pilot14','long14','ritual14','plus14']:
        for x in rows(d/stage/'all.csv'):
            tag={'Current': 'Current', 'E85-M': 'E85-M', 'S8-12': 's8_fused_hi', 'S10-20': 's10_pairLite', 'S13-22': 's13_high', 'S13-24': 's13_lite', 'S14-26': 's14_merge', 'S14-27': 's14_both', 'S14-28': 's14_plain', 'S14-29': 's14_delta', 'S14-30': 's14_peak'}.get(x['method'],x['method'])
            found,=[v for v in all_points if v['case']==x['case']and v['name']==tag]
            assert found['sha256']==x['stream']
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test();inputs();clocks();rates(d,'s14');verify_native()
    for k in ['static','online','reuse','center']:rates(d/k,k)
    assert sum(sum(int(row[k])for k in ('I_sig','I_level','B_sig','B_level'))for row in rows(d/'check14.csv'))==17480832
    for x in rows(d/'s14_pieces.csv'):
        assert int(x['bits'])-int(x['ref_bits'])==int(x['delta_bits'])==int(x['idr_delta'])+int(x['after_idr_delta'])
    z=rows(d/'oracle14.csv')
    assert len(z)==72 and sum(int(x['events'])for x in z)==9219028
    for x in z:
        assert all(float(x[k])>0 for k in ['identity','affine','online','unconstrained'])
        for order in [('unconstrained','monotone','affine','identity'),('monotone','K8','K4','K2','K1')]:
            assert all(float(x[i])<=float(x[j])+1.e-5 for i,j in zip(order,order[1:]))
    assert len(rows(d/'s14_points.csv'))==660 and len(rows(d/'s14_curves.csv'))==825
    assert len(rows(d/'s14_qp.csv'))==3300 and len(rows(d/'s14_pieces.csv'))==610
    assert sum(int(v['bytes'])for v in rows(d/'table14.csv'))==3264
    assert len(rows(d/'visits.csv'))==122
    assert sha(root/'source/Lib/CommonLib/Atg9Calibration.h')==json.loads((d/'freeze14.json').read_text())['hashes']['scripts/atg_e9/coherence14.h']
    print('E9-S14 release verified')
