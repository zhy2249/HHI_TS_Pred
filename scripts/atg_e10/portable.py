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
def curve(idx,title,name,ref='Current'):
    a=[]
    for q in (22,27,32,37):
        u=dict(qp=q,anchor_record_status='pass',status='measured')
        for k,m in [('anchor',ref),('test',name)]:
            x=idx[title,m,q]
            assert int(x['bits'])>0 and int(x['file_bits'])>=int(x['bits'])
            u.update({k+'_'+j:float(x[j])for j in METRICS})
        a.append(u)
    v=sequence_result(a);assert v['status']=='complete' and v['max_vba_gap_pp']<1.e-8
    return v
def test():
    assert __debug__
    self_test();table=P/'results';num=0
    for folder in ['A0','Study','Final']:
        v=table/folder;c=json.loads((v/'catalog.json').read_text())
        for k,z in c['sources'].items():assert sha(v/k)==z,k
    for folder,tag in [('A0','history'),('A0','A0'),('Study','U1'),('Study','U2'),('Study','U3'),('Study','U3control'),('Study','controls'),('Study','B'),('Final','native')]:
        f=table/folder;pt=rows(f/(tag+'_points.csv'));cv=rows(f/(tag+'_curves.csv'))
        for v in cv:
            idx={(p['title'],p['name'],int(p['qp'])):p for p in pt if p['scope']==v['scope']}
            match(v,curve(idx,v['title'],v['method'],v['reference']));num+=1
        if tag in ('B','native'):continue
        for v in rows(f/(tag+'_means.csv')):
            sub=[x for x in cv if x['scope']==v['scope']and x['method']==v['method'] and v['category']in ('CE',x['category'])]
            assert len(sub)==int(v['sequences'])
            match(v,{k:stat.mean(float(x[k])for x in sub)for k in BD})
    for k in ['U2','U3']:
        p=table/'Study';de=rows(p/(k+'_decoded.csv'))
        assert len(de)==240 and all(x['samples']==x['current'] and x['frames']==x['md5']for x in de)
        by={(x['case'],x['method']):x for x in de}
        for x in rows(p/(k+'_points.csv')):assert by[x['case'],x['name']]['input']==x['sha256']
    z=rows(table/'Final/native_points.csv')
    assert len(z)==24 and len({x['case'] for x in z})==8
    for x in z:
        base=next(j for j in z if j['name']=='Current'and j['case']==x['case'])
        assert x['md5']==x['frames']=='3'and x['decoder_recon']==x['recon']==base['recon']
        assert x['encoder_recon']==x['recon']or (x['name']=='Current'and x['check']=='hash_SEI')
    for path in (P/'weights').glob('*/*/*.bound'):
        cells=path.read_text().splitlines();n,d=map(int,cells[0].split())
        assert d==6 and len(cells)==1+n*65
        for i in range(n):
            q=list(map(int,cells[1+65*i].split()));assert len(q)==12 and all(0<=j<320 for j in q[::2])
            for row in cells[2+65*i:66+65*i]:
                a,l,h=map(int,row.split());assert -18<=a<=18 and 0<=l<=h<=96
    q=(P/'core/Rows.inc').read_text().split('{',1)[1];words=list(map(int,re.findall(r'\d+',q)))
    assert len(words)==97*512
    for j in range(512):
        arr=words[j::512];assert arr==sorted(arr)and arr[48]==j
    print('verified',num,'4-QP curves, data hashes, reconstruction receipts, interval weights and 512 ordered output columns')
if __name__=='__main__':test()
