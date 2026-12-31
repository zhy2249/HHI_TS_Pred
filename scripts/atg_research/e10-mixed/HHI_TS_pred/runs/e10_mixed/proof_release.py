from prepare_docs import *
import zipfile
import math
def read_file(f):
 assert f.stat().st_size>0
 return rows(f)
def check(a,b):assert abs(float(a)-float(b))<1e-8,(a,b)
def verify():
 ledger.self_test()
 new=R.parents[2]/'source.zip';old=B/'e10-models/source.zip'
 assert sha(new)==load('freeze.json')['new'] and sha(old)==load('freeze.json')['parent']
 with zipfile.ZipFile(new)as x,zipfile.ZipFile(old)as y:
    assert x.namelist()==y.namelist()and x.testzip()is None and y.testzip()is None
    assert len(x.namelist())==344 and sum(not i.is_dir()for i in x.infolist())==324
    for s in x.namelist():
        assert s.startswith('source/')
        if s.endswith('/'):continue
        assert x.read(s)==(R/'prod3'/s).read_bytes()==(R/'frozen'/s).read_bytes()
 for row in read_file(data/'external_catalog.csv'):assert row['sha256']==sha(attach/row['source'])
 summary=read_file(data/'summary.csv');ss=read_file(data/'streams.csv')
 assert len(ss)==144 and sum(int(v['md5'])for v in ss)==4680
 assert len(read_file(data/'rejection.csv'))==16
 assert len(read_file(data/'native.csv'))==16
 assert len(read_file(data/'full_native.csv'))==2
 assert len(read_file(data/'legacy_dec.csv'))==10
 for p in ['','external_']:
    pts=read_file(data/(p+'points.csv'));curves=read_file(data/(p+'curves.csv'));qs=read_file(data/(p+'qp.csv'))
    cols=('config','sequence','group')if p else ('config','sequence','anchor','variant')
    match=lambda a,b:all(a[n]==b[n]for n in cols)
    assert len(pts)==4*len(curves)==len(qs)
    for point in pts:
        for a in ['anchor','test']:
            for key in ledger.METRICS:point[a+'_'+key]=float(point[a+'_'+key])
        point['qp']=int(point['qp'])
    for curve in curves:
        g=[r for r in pts if match(curve,r)]
        info=ledger.sequence_result(g);assert info['status']=='complete'
        for name in ledger.BD:check(info[name],curve[name])
        for qp in qps:
            v,=[r for r in qs if match(r,curve)and int(r['qp'])==qp]
            calc=ledger.qp_result(g,qp)
            for name in ledger.BD:check(v[name],calc[name])
    for line in read_file(data/(p+'summary.csv')):
        selected=[v for v in curves if all(v[n]==line[n]for n in cols if n!='sequence')and(line.get('cl','all')in ('all',v.get('cl','all')))]
        assert len(selected)==int(line['n'])
        for name in ledger.BD:check(line[name],st.mean(float(v[name])for v in selected))
 print('curves and QP PASS')
 x=read_file(data/'clock_rounds.csv');p=read_file(data/'clock_point.csv')
 assert len(x)==512 and len(p)==128 and len(set(v['boot']for v in x))==1
 for pt in p:
    same=[y for y in x if y['case']==pt['case']]
    assert len({y['core']for y in same})==1
    for col,method in [('cpu_s',pt['method']),('ref_s','ref'),('paired_s',pt['paired'])]:
        a=[float(v['cpu'])for v in same if v['name']==method];assert len(a)==4
        check(pt[col],st.median(a))
 for row in read_file(data/'clock_summary.csv'):
    entries=[q for q in p if row['config']in ('both',q['config'])and row['title']in ('all',q['title'])and row['method']==q['method']]
    assert len(entries)==int(row['n'])
    score=lambda key:sum(float(v[key])for v in entries)
    check(row['ratio'],100*score('cpu_s')/score('ref_s'));check(row['paired_pct'],100*(score('cpu_s')/score('paired_s')-1))
 print('CPU PASS')
 for f in [*data.glob('*.md'),*doc.glob('*.md')]:
    for target in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        g=f.parent/target.split('#')[0];assert g.exists(),g
 for p in (R/'results').glob('*.csv'):
    if p.name=='frames.csv':continue
    if p.name=='clock_rounds.csv':
        raw=rows(p);assert len({r['boot']for r in raw})==1
        for r in raw:r['boot']='session-1'
        assert raw==rows(data/p.name)
        continue
    assert sha(p)==sha(data/p.name),p
 print('source, links and ledger PASS')
if __name__=='__main__':verify()
