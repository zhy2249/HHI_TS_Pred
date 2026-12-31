"""Validate the complete release from its four-point and timing sources. No test video is needed."""
from pathlib import Path
import csv,sys,json,tempfile,subprocess,math,statistics as st
from rates import curve,rows,BD,self_test
from summary import summarize
from remux import count
from time85 import sha
from audit85 import source
root=Path(__file__).resolve().parents[2]
dst=root/'docs/experiments/results/atg_e85_20261216'
def same(a,b):assert math.isclose(float(a),float(b),abs_tol=1.e-8),(a,b)
def calc(sc,allpts,seq,qp,means):
    points={(v['title'],v['name'],int(v['qp'])):v for v in allpts}
    assert len(points)==len(allpts)
    for x in allpts:
        assert int(x['bits'])>0 and int(x['file_bits'])>=int(x['bits'])
        rate={'RaceHorsesC':30,'FourPeople':60,'Johnny':60,'BasketballDrill':50}[x['title']]
        same(x['rate_kbps'],int(x['bits'])*rate/int(x['frames'])/1000)
        cur=points[x['title'],'Current',int(x['qp'])]
        same(cur['rate_kbps'],x['current_rate_kbps'])
        for k in ('y','u','v'):
            same(x['psnr_'+k+'_db'],cur['psnr_'+k+'_db'])
    for x in seq+qp:
        result=curve(points,x['title'],x['reference'],x['method'],int(x['replaced'])if 'replaced' in x else None)
        for field in BD:same(x[field],result[field])
        assert float(x['gap'])<1.e-8
    for x in means:
        matches=[v for v in seq if (v['method'],v['reference'])==(x['method'],x['reference'])]
        assert 4*len(matches)==int(x['points']) and int(x['points'])==(4 if sc=='extra' else 8)
        for k in BD:same(x[k],st.mean(float(u[k]) for u in matches))
    print(sc,len(allpts),'points',len(seq),'curves',len(qp),'one-point substitutions')
def check_rd():
    self_test()
    files=('points','curves','qp','means')
    sp={k:rows(dst/('supplement_'+k+'.csv'))for k in files}
    for sc in ('main','hold','history','transfer','extra'):
        a={k:[x for x in sp[k] if x['scope']==sc]for k in files}
        if sc!='extra':
            for k in files:a[k]+=rows(dst/(sc+'_'+k+'.csv'))
            assert len(a['points'])==56
        else:assert len(a['points'])==28
        calc(sc,*(a[k] for k in files))
def check_clocks():
    with tempfile.TemporaryDirectory() as tmp:
        for name in ['time/main','time/hold','time/history','supplement_time/main','supplement_time/complex']:
            p=dst/name;z=Path(tmp)/name
            summarize(p,z)
            for f in ('summary','cycles','points','groups'):
                a,b=[rows(dir/(f+'.csv')) for dir in (p,z)]
                assert len(a)==len(b)>0
                for x,y in zip(a,b):
                    for k,v in x.items():
                        if v!=y[k]:same(v,y[k])
            meta=json.loads((p/'meta.json').read_text())
            assert meta['cpu']==[10]
            assert all(v['sha256']==meta['hashes'][v['method']] for v in rows(p/'summary.csv'))
def check_matrix(ids,scope):
    from collections import Counter
    from streams import nal,typ
    from remux import signal,marks
    tags=dict(marks)
    tags[9]=0xe853
    def sps(blob):
        item,=[unit for _,unit in nal(blob) if typ(unit)==17]
        return item
    assert sha(dst/'inputs.csv')==ids['verified_inputs']
    assert sha(dst/'frozen.json')==ids['freeze']
    for k,v in json.loads((dst/'frozen.json').read_text())['inputs'].items():
        assert sha(root/k)==v
    inputs=rows(dst/'inputs.csv')
    by={};info={};files={}
    assert len(inputs)==370
    for v in inputs:
        k=v['case'],v['mode']
        fields=v['sha256'],v['bits'],v['file_bytes'],v['frames'],v['scope']
        assert by.setdefault(k,fields)==fields
        assert info.setdefault(v['case'],v['scope'])==v['scope']
        if scope:files[k]=scope/v['archive']/v['case']/('v'+v['mode']+'.bin')
    assert Counter(info.values())==ids['cases']
    assert set(by)=={(c,m)for c in info for m in ids['modes']}
    pts=sum((rows(dst/(kind+'_points.csv'))for kind in ids['files']),[])+rows(dst/'other.csv')
    assert len(pts)==len(by)==len({(v['case'],v['mode'])for v in pts})==266
    for v in pts:
        case=v['case'];sig,nb,size,n,tag=by[case,v['mode']]
        assert sig==v.get('sha256',v.get('hash')) and nb==v['bits'] and int(size)*8==int(v['file_bits']) and tag==v['scope']
        if 'current_bits'in v:
            assert by[case,'0'][1]==v['current_bits'] and v['frames']==n
            assert all(v['psnr_'+k+'_db']==v['current_psnr_'+k+'_db']for k in 'yuv')
    proofs=rows(dst/'supplement_checks.csv')
    assert len({v['case']for v in proofs})==38
    for v in proofs:
        c=v['case']
        assert v['hashes']==v['frames']==by[c,'9'][3] and v['input_sha']==by[c,'9'][0]
        assert by[c,'9'][1]==v['S_bits'] and by[c,'8'][1]==v['H_bits']
        assert int(v['saving'])==int(v['H_bits'])-int(v['S_bits'])
    s,=rows(dst/'supplement_native.csv')
    assert s['encoder']==ids['programs']['CP2']['Encoder'] and s['decoder']==ids['programs']['CP2']['Decoder']
    assert s['sha256']==by[s['case'],'9'][0] and s['frames']=='3'
    profiles=rows(dst/'profile_checks.csv')
    assert len(profiles)==7 and sum(v['result']=='rejected'for v in profiles)==1
    for v in profiles:
        assert v['stream_sha']==by[v['case'],v['mode']][0]
        if v['result']=='rejected':
            assert v['mode']=='9' and v['program_sha']==ids['programs']['cold']['Decoder']
        else:
            assert v['reconstruction_sha']==s['rec'] and v['frames_verified']=='3'
            assert v['program_sha']==(ids['cp2_analysis']if v['decoder']=='DecoderAnalyserApp'else s['decoder'])
    coder=rows(dst/'encoding_time.csv')
    assert len(coder)==len(set(x['core']for x in coder))==6 and coder[0]['mode']=='0'
    for v in coder:
        assert v['stream']==by[v['case'],v['mode']][0] and v['reconstruction']==s['rec']
        assert v['encoder']==ids['programs']['CP1']['Encoder']
        same(v['pct_current'],100*float(v['user_s'])/float(coder[0]['user_s']))
    for x in rows(dst/'controls.csv'):
        if x['component']=='encoder':
            assert int(x['exit'])in ((2,)if x['mode']=='-1'else(0,1))
        else:
            fail=x['binary']==ids['programs']['off']['Decoder'] and x['mode'] in ('7','8')
            assert (x['exit'],x['hashes'])==(('1','0') if fail else ('0','2'))
    a=rows(dst/'events.csv')
    for v in rows(dst/'event_summary.csv'):
        g=[x for x in a if x['scope']==v['scope']and x['profile']==v['method']and v['phase']in('all',x['phase'])]
        for col in list(v)[3:]:assert sum(int(x[col])for x in g)==int(v[col]),(col,v)
    for v in rows(dst/'ablation.csv'):
        assert int(v['interaction'])==int(v['drop_both'])-int(v['drop_four'])-int(v['drop_cal'])
        assert int(v['restore_overlap'])==int(v['f_gain_bits'])-int(v['sum_restores'])
    if scope:
        for folder,digest in ids['input_manifest'].items():assert sha(scope/folder/'cases.json')==digest
        for case in info:
            raw=files[case,'0'].read_bytes()
            for m,mark in tags.items():
                if m:assert sps(files[case,str(m)].read_bytes())==sps(signal(raw,mark)),(case,m)
    print('38 inputs x 7 methods, rate, profile, ablation, controls and encoder checks OK')


def check_report():
    """Match the typeset rate tables to the independently recomputed columns."""
    def contents(report):
        text=(dst.parents[1]/'atg_e85'/report).read_text()
        return [[s.strip()for s in row[1:-1].split('|')]for row in text.splitlines() if row.startswith('|')and row.endswith('|')]
    def pct(x,prec=5):return f"{float(x):+.{prec}f}%".replace('-','−')
    def find(data,ref,test,title=None):
        row,=[r for r in data if r['reference']==ref and r['method']==test and (title is None or r['title']==title)]
        return row
    q=contents('04_rates.md')
    b=contents('06_extension.md')
    refs=['Current','E4.1','E8.2','E8.3-F']
    methods=['E85-B','E85-H']
    for k in methods:
        for a in refs:
            v=find(rows(dst/'main_means.csv'),a,k)
            assert [k[-1],('F'if a=='E8.3-F'else a)]+[pct(v[f]) for f in BD] in q,(a,k)
    for sc,name,tag in [('main',None,'三帧主测'),('hold','独立三帧','三帧另位置'),
                        ('history','主组 32 帧','32 帧主组'),('transfer','跨位置 32 帧','32 帧跨位置'),
                        ('extra',None,'RaceHorsesC 128 单片名')]:
        supp=[v for v in rows(dst/'supplement_means.csv')if v['scope']==sc]
        assert [tag]+[pct(find(supp,a,'E85-S')['bd_611_pct']) for a in refs+['E85-H']] in b,sc
        if sc=='extra':continue
        if name:
            for m in methods:
                assert [name,m[-1]]+[pct(find(rows(dst/(sc+'_means.csv')),a,m)['bd_611_pct'])for a in refs] in q,(name,m)
        v=rows(dst/(sc+'_curves.csv'))
        for title,start in set((r['title'],r['start'])for r in v):
            assert [title+' '+start]+[pct(find(v,a,m,title)['bd_611_pct'],4)for a in refs[2:]for m in methods]in q,title
    tables=contents('07_time.md')
    for sc,title in [('main','主测三帧'),('hold','独立三帧'),('history','主组 32 帧')]:
        for z in rows(dst/('time/'+sc+'/summary.csv')):
            m=z['method']
            if m=='SelfCurrent':continue
            n={'E85-B':'B','E85-H':'H','F2':'E8.4 F2','J1':'E8.3-F J1'}.get(m,m)
            if m=='F2'and sc!='main':n='F2'
            assert any(t[:4]==[title,n,f"{float(z['cpu_s']):.4f}",f"{float(z['pct_Current']):.2f}%"]for t in tables),(sc,n)
    print('Report BD-rate and CPU tables match data')


def check(scope=None):
    check_rd()
    check_clocks()
    check_report()
    data=rows(dst/'decode.csv');native=rows(dst/'native.csv')
    assert len(data)==260 and len(native)==84
    assert len({(v['case'],v['output_sha'])for v in data})==26
    assert all(v['md5_ok']==v['frames'] for v in data)
    assert sum(int(v['frames'])for v in data if v['program']=='CP1')==1854
    matrix={(v['case'],int(v['mode'])):v for v in data if v['program']=='CP1'}
    assert len(matrix)==156
    for v in native:
        z=matrix[v['case'],int(v['mode'])]
        assert v['sha256']==z['input_sha'] and v['rec']==z['output_sha']
    assert len([v for v in native if v['scope']=='main' and int(v['mode'])>=7])==16
    assert len(rows(dst/'controls.csv'))==63
    assert len(rows(dst/'supplement_checks.csv'))==38
    x=rows(dst/'parity.csv')
    assert len(x)==47 and sum(int(v['regular']) for v in x)==26253357
    assert sum(int(v['pictures']) for v in x)==477
    ids=json.loads((dst/'catalog.json').read_text())
    check_matrix(ids,scope)
    for name,digest in ids['src'].items():assert sha(root/name)==digest,name
    if (root/'E85-SHA256SUMS').exists():assert sha(root/'E85-SHA256SUMS')==ids['manifest']
    if scope:
        source(scope/'streams')
        for v in rows(dst/'inputs.csv'):
            f=scope/v['archive']/v['case']/('v'+v['mode']+'.bin')
            assert sha(f)==v['sha256'] and count(f.read_bytes())==int(v['bits']) and f.stat().st_size==int(v['file_bytes'])
    print('E8.5 release checks OK')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    check(Path(sys.argv[1])if len(sys.argv)>1 else None)
