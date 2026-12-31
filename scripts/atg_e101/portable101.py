"""Offline validation of the supplied estimates, codebooks and checksums. Does not launch the encoder."""
from pathlib import Path
import sys,csv,hashlib,json,re,statistics as stat,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'calculator'))
from ts_results_ledger import sequence_result,BD,self_test,METRICS
def rows(f):
    with f.open(encoding='utf8',newline='')as data:return list(csv.DictReader(data))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def match(a,b):
    for col in BD:assert abs(float(a[col])-float(b[col]))<1.e-8,(a,b,col)
def curve(idx,title,name,ref='Current',replace=None):
    a=[]
    for q in (22,27,32,37):
        u=dict(qp=q,anchor_record_status='pass',status='measured')
        for k,m in [('anchor',ref),('test',name if replace in (None,q) else ref)]:
            x=idx[title,m,q]
            assert int(x['bits'])>0
            if 'file_bits' in x:assert int(x['file_bits'])>=int(x['bits'])
            else:assert x['name'] in ('E4.1','E85-H','E85-M','U3-syntax','U3p-deep','A0-NT')
            u.update({k+'_'+j:float(x[j])for j in METRICS})
        a.append(u)
    v=sequence_result(a);assert v['status']=='complete' and v['max_vba_gap_pp']<1.e-8
    return v
def test():
    assert __debug__
    self_test()
    table=P/'results';core=table/'Core';fin=table/'Final'
    for name in ('Core','Final'):
        e=table/name
        for f,h in json.loads((e/'catalog.json').read_text())['sources'].items():assert sha(e/f)==h
    num=sub=0;allidx={}
    for p,t in [(core,x)for x in ('A','Adapt','B','C','D','E','F','G','primary','ClassB')]+[(fin,'native')]:
        pt=rows(p/(t+'_points.csv'));seq=rows(p/(t+'_curves.csv'if t!='primary'else 'primary_titles.csv'))
        for r in seq:
            idx={(x['title'],x['name'],int(x['qp'])):x for x in pt if x['scope']==r['scope']}
            match(r,curve(idx,r['title'],r['method'],r['reference']));num+=1
        if t in ('ClassB','native'):continue
        for r in rows(p/(t+'_qp.csv')):
            idx={(x['title'],x['name'],int(x['qp'])):x for x in pt if x['scope']==r['scope']}
            match(r,curve(idx,r['title'],r['method'],r['reference'],int(r['replaced'])));sub+=1
        for row in rows(p/(t+'_means.csv')):
            a=[r for r in seq if r['method']==row['method']and r['scope']==row['scope']and row['category']in ('CE',r['category'])]
            assert len(a)==int(row['sequences']) and int(row['wins'])==sum(float(q['bd_611_pct'])<0 for q in a)
            match(row,{k:stat.mean(float(q[k])for q in a)for k in BD})
    full=rows(core/'primary_points.csv');assert len(full)==432
    for name in ['A1','C1','D1','E1','E2','F1','F2','G1']:
        y=rows(core/(name+'_decoded.csv'));assert len(y)==48
        for u in y:
            assert u['samples']==u['current']and u['md5']==u['frames']
            assert u['input']==next(x['sha256']for x in full if x['case']==u['case'] and x['name']==name)
    native=rows(fin/'native_points.csv')
    assert len(native)==40
    for v in native:
        h=next(x for x in native if x['case']==v['case']and x['name']=='Current')
        assert v['md5']=='3' and v['encoder_recon']==v['decoder_recon']==h['recon']
    ci={(x['title'],x['name'],int(x['qp'])):x for x in full if x['scope']=='CE32'}
    for legacy in rows(core/'legacy.csv'):ci[legacy['title'],legacy['name'],int(legacy['qp'])]=legacy
    comps=rows(core/'direct_titles.csv')
    for x in comps:match(x,curve(ci,x['title'],x['method'],x['reference']))
    timings=rows(fin/'timing.csv')
    for row in rows(fin/'timing_summary.csv'):
        if row['set']!='overall':continue
        c,t=[sum(float(k['cpu'])for k in timings if k['tag']==v and k['bench']==row['bench'])for v in ('Current',row['tag'])]
        assert abs(t*100/c-float(row['ratio']))<1.e-8
    print('pass',num,'curves',sub,'conditional-QP evaluations',len(comps),'direct curves',len(timings),'timings')
if __name__=='__main__':test()

