"""Read-only audit of the packaged S16 checkpoint. Never starts either codec."""
from pathlib import Path
import json,sys,csv,math,hashlib,re,statistics as st
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'scripts/atg_e85'),str(root/'scripts/atg_e81'),str(root/'scripts')]
from rates import curve,BD,self_test,rows
from remux import signal,count
from streams import nal,typ
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def near(a,b):assert math.isclose(float(a),float(b),abs_tol=1.e-8),(a,b)
d=root/'docs/experiments/results/atg_e9_20261217/part10'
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
        for key,sub in ([('means',y),('class',y)] if stem=='s16' else [('means',y)]):
            for m in rows(path/(stem+'_'+key+'.csv')):
                if m['scope']!=tag:continue
                pick=[v for v in sub if all(m[k]==v[k]for k in ('method','reference','scope','category','replaced')if k in m)]
                assert len(pick)==int(m['sequences'])
                for k in BD:near(m[k],st.mean(float(v[k])for v in pick))
    print(stem,len(a),'points',len(y),'curves',len(z),'substitutions')
def clocks():
    for stage in ('pilot16','long16','ritual16','plus16','repeat16'):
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
    assert sha(root/'E9-SHA256SUMS')==ids['S16']['source']
    for line in (root/'E9-SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1);assert sha(root/name)==h,name
    assert len(rows(d/'gates.csv'))==363
    data=rows(d/'s16_points.csv')+rows(d/'s16_market.csv')
    modes={'Current': 0, 'E85-M': 59477, 's13_high': 59686, 's14_merge': 59690, 's14_plain': 59692, 's14_peak': 59694, 's16_main': 59695, 's16_batch': 59696, 's16_light': 59697, 's16_expand': 59698, 's16_expandB': 59699}
    valid={(v['case'],v['name']):v for v in data if v['name']in modes}
    assert len(valid)==671
    mapped=rows(d/'checks.csv')
    assert len(mapped)==305
    for m in ('s16_main', 's16_batch', 's16_light', 's16_expand', 's16_expandB'):
        sample=[v for v in mapped if v['algorithm']==m]
        assert len(sample)==61 and sum(int(v['checked'])for v in sample)==1131
        assert all(v['decoder']==ids['S16']['apps']['DecoderApp'] and v['output']==v['cur_sha'] and v['input']==valid[v['case'],m]['sha256'] for v in sample)
    media=root.parent/'E9-S16-streams'
    if media.is_dir():
        for (case,k),record in valid.items():
            p=media/case/(k+'.bin')
            assert sha(p)==record['sha256'] and count(p.read_bytes())==int(record['bits']) and p.stat().st_size*8==int(record['file_bits'])
            if k!='Current':assert sps(p.read_bytes())==sps(signal((media/case/'Current.bin').read_bytes(),modes[k]))
        print('671 bitstreams and SPS checked')
def verify_native():
    trial=rows(d/'native.csv')
    assert len(trial)==2
    programs=json.loads((d/'catalog.json').read_text())['S16']['apps']
    verified=rows(d/'checks.csv')
    all_points=rows(d/'s16_points.csv')
    for v in trial:
        found,=[x for x in verified if x['algorithm']==v['name'] and x['case']==v['case']]
        pt,=[x for x in all_points if x['name']==v['name'] and x['case']==v['case']]
        assert found['input']==v['input']==pt['sha256'] and v['output']==found['cur_sha'] and v['exact']=='True'
        assert v['decoder']==programs['DecoderApp'] and v['encoder']==programs['EncoderApp']
        assert pt['bits']==v['bits'] and int(pt['file_bits'])==8*int(v['bytes'])
    for stage in ['pilot16','long16','ritual16','plus16','repeat16']:
        for x in rows(d/stage/'all.csv'):
            tag={'Current': 'Current', 'E85-M': 'E85-M', 'S13-22': 's13_high', 'S14-26': 's14_merge', 'S14-28': 's14_plain', 'S14-30': 's14_peak', 'S16-31': 's16_main', 'S16-32': 's16_batch', 'S16-33': 's16_light', 'S16-34': 's16_expand', 'S16-35': 's16_expandB'}.get(x['method'],x['method'])
            found,=[v for v in all_points if v['case']==x['case']and v['name']==tag]
            assert found['sha256']==x['stream']
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test();inputs();clocks();rates(d,'s16');verify_native()
    for k in ['proj26','proj28','proj30']:rates(d/k,k)
    for x in rows(d/'s16_pieces.csv'):
        assert int(x['bits'])-int(x['ref_bits'])==int(x['delta_bits'])==int(x['idr_delta'])+int(x['after_idr_delta'])
    assert len(rows(d/'s16_points.csv'))==660 and len(rows(d/'s16_curves.csv'))==825 and len(rows(d/'s16_qp.csv'))==3300
    assert len(rows(d/'s16_pieces.csv'))==610 and len(rows(d/'visits.csv'))==854
    t=rows(d/'s16_points.csv')+rows(d/'extra.csv')
    for v in rows(d/'interaction.csv'):
        p={(x['title'],x['name'],int(x['qp'])):x for x in t if x['scope']==v['scope']}
        test=curve(p,v['title'],v['reference'],v['method'])
        for k in BD:near(test[k],v[k])
    assert len(rows(d/'bounds16.csv'))==120 and max(int(v['absolute_upper'])for v in rows(d/'bounds16.csv'))==99745792
    freeze=json.loads((d/'freeze16.json').read_text())
    for filename,inputname in [('Atg9Score.h','engine16.hpp'),('Atg9FilterWeights.inc','Atg9FilterWeights.inc')]:
        assert sha(root/'source/Lib/CommonLib'/filename)==freeze['hashes']['scripts/atg_e9/'+inputname]
    assert freeze['decoder_reference_percent']==108
    print('E9-S16 release verified')
