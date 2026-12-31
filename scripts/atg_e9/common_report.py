from foundation import *
import shutil,statistics as st,math
baseD=D.parent;outD=D/'atg_e9_20261217'
d=baseD/'atg_e9'
def write(p,s):p.parent.mkdir(exist_ok=True,parents=True);p.write_text(s.strip()+'\n')
def insert(p,needle,content,slug):
    s=p.read_text()
    if slug in s:return
    assert s.count(needle)==1,(p,needle)
    p.write_text(s.replace(needle,content.strip()+'\n\n'+needle))
def cp(src,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.is_file()or sha(src)!=sha(dest):shutil.copyfile(src,dest)
def pct(n,prec=5):return f'{float(n):+.{prec}f}%'.replace('-','−')
def values(v):return '|'.join(pct(v[k])for k in BD)
def proof_same(x,y):assert math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-8),(x,y)
def recheck(path,key):
    means=rows(path/(key+'_means.csv'));seq=rows(path/(key+'_curves.csv'));subs=rows(path/(key+'_qp.csv'))
    points=rows(path/(key+'_points.csv'))
    assert len(subs)==4*len(seq)
    for sc in sorted({z['scope']for z in points}):
        p={(x['title'],x['name'],int(x['qp'])):x for x in points if x['scope']==sc}
        assert len(p)==sum(1 for v in points if v['scope']==sc)
        for z in seq+subs:
            if z['scope']!=sc:continue
            y=curve(p,z['title'],z['reference'],z['method'],int(z['replaced']) if 'replaced'in z else None)
            assert y['gap']<1e-8
            for col in BD:proof_same(y[col],z[col])
        for v in (x for x in means if x['scope']==sc):
            g=[z for z in seq if (v['scope'],v['reference'],v['method'])==(z['scope'],z['reference'],z['method'])]
            assert len(g)==int(v['sequences'])
            for col in BD:proof_same(v[col],st.mean(float(z[col]) for z in g))
    return len(points),len(seq),len(subs)
def check_clock(folder):
    q=json.loads((folder/'meta.json').read_text());assert q['cpu']==[10]
    f=rows(folder/'all.csv')
    cases=q['cases'];modes=q['programs'];n=q['repeats']
    assert len(f)==len(cases)*n*len(modes)and n==len(modes)
    assert modes['Current']==sha(src/'DecoderApp') and modes['E85-M']==sha(m/'DecoderApp')
    assert all(v['program']==modes[v['method']] and int(v['md5'])==int(v['case'].split('_f')[-1].split('_q')[0])for v in f)
    total=Counter()
    for k in cases:
        for method in modes:
            x=[a for a in f if a['case']==k and a['method']==method]
            assert {int(z['pos'])for z in x}==set(range(n)) and {int(z['cycle'])for z in x}==set(range(n))
            total[method]+=st.median(float(z['cpu'])for z in x)
    assert len(rows(folder/'means.csv'))==len(modes)
    for v in rows(folder/'means.csv'):
        proof_same(total[v['method']],v['seconds'])
        proof_same(100*total[v['method']]/total['Current'],v['pct_Current'])
    return total
from collections import Counter
def app_info(stage):
    p=r/'versions'/stage;meta=json.loads((p/'identity.json').read_text());assert sha(p/'HHI/E9-SHA256SUMS')==meta['source']
    for app,v in meta['apps'].items():assert sha(p/app)==v
    return meta
def links(stage,name,title,ledger,experiment):
    slug=f'atg_e9_20261217/{stage}'
    marker='## 2026-12-17 · E9.0'
    desc=f'## 2026-12-17 · {title}\n\n'
    insert(baseD/'README.md','- [E9　统一',f'- [{title}](atg_e9/{name}) · [数据和来源](results/{slug}/README.md)',slug)
    insert(d/'README.md','当前仅有阶段证据',f'[{title}]({name}) · [数据和来源](../results/{slug}/README.md)',slug)
    insert(D/'README.md',marker,desc+f'[口径及逐点记录]({slug}/README.md)',slug)
    insert(baseD/'TS_Predictor_Experiment_Log.md',marker,desc+f'[报告](atg_e9/{name}) · [结果来源](results/{slug}/README.md)\n\n'+experiment,slug)
    insert(baseD/'TS_Predictor_Results_Ledger.md',marker,desc+f'[逐序列和逐 QP 数据](results/{slug}/README.md)\n\n'+ledger,slug)

