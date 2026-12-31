"""Run with Python 3.10+ from the TQ7 materials folder. No input video needed."""
import csv,json,sys,statistics,math,hashlib,zipfile
from pathlib import Path
f=Path(__file__).resolve().parent
sys.path.insert(0,str(f/'scripts'))
import ts_results_ledger as ledger
D=f/'tables'
def read(name):
 with (D/(name+'.csv')).open(encoding='utf-8')as fp:return list(csv.DictReader(fp))
def eq(a,b,tol=1e-9):
 if not math.isclose(float(a),float(b),abs_tol=tol,rel_tol=tol):raise ValueError((a,b))
def curve(tag,models):
 pts=read(tag+'_points');target=read(tag+'_curves');qps=read(tag+'_qps');tot=read(tag+'_results')
 signals=read(tag+'_signals')
 assert len(pts)==8*len(models) and len(target)==2*len(models)and len(qps)==len(pts) and len(signals)==8*(1+len(models))
 for model in models:
    T=[]
    for seq in ('RaceHorsesC','FourPeople'):
        def same(q):return q['model']==model and q['sequence']==seq
        lines=[t for t in pts if same(t)]
        assert len(lines)==4
        for a in lines:
            a['qp']=int(a['qp'])
            for side,method in [('anchor','Current'),('test',model)]:
                x,=[t for t in signals if t['key']==a['key'] and t['method']==method]
                assert x['md5']=='3'and x['n']=='3' and x['stream']==a[side+'_sha']and int(x['qp'])==a['qp']
                for col in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):
                    a[side+'_'+col]=float(a[side+'_'+col])
                    eq(a[side+'_'+col],x[col[5].upper()if col.startswith('psnr')else col])
                eq(x['bits'],a[side+'_bits']);eq(float(x['bits'])*float(x['fps'])/3000,x['rate_kbps'])
        r=ledger.sequence_result(lines);tr,=[t for t in target if same(t)]
        assert r['status']=='complete'
        for key in ledger.BD:eq(tr[key],r[key])
        T.append(r)
        for qp in (22,27,32,37):
            v=ledger.qp_result(lines,qp);qr,=[t for t in qps if same(t)and int(t['qp'])==qp]
            assert v['status']=='calculated'
            for key in ledger.BD:eq(v[key],qr[key])
    tr,=[t for t in tot if t['model']==model]
    for key in ledger.BD:eq(statistics.mean(r[key]for r in T),tr[key])
    print(tag,model,*(round(float(tr[key]),6)for key in ledger.BD))
def extras():
 for name in ['exact','transfer']:
    r=read(name);assert len(r)==(8 if name=='exact'else 9)
    assert all(t['bad']=='0'and len(t['sha'])==64 for t in r)
    print(name,sum(int(t['samples'])for t in r),'matched')
 d=read('net_long')
 for r in d:eq(float(r['eq'])-2400*int(r['headers'])/int(r['bits']),r['net'])
 for s,sel in zip(read('summary_long'),(d[:4],d[4:8],d[:8],d[8:])):
    eq(statistics.mean(float(t['net'])for t in sel),s['net'])
    eq(sum(float(t['net'])*int(t['bits'])for t in sel)/sum(int(t['bits'])for t in sel),s['pooled'])
 u=read('shadow_units');b=read('shadow_bills');assert len(u)==1654 and len(set(t['id']for t in u))==1654
 for m in b:
    v=sum(float(t[m['mode']])for t in u);eq(v,m['G']);eq(v*100/int(m['bits']),m['eq'])
 for tag,n in [('decode',6),('encode',4)]:
    src=read(tag+'_rounds');ts=read(tag+'_summary')
    for h in ts:
        p=[q for q in src if q['key']==h['key'] and q['mode']==h['mode']]
        assert len(p)==n and len({z['core']for z in p})==1
        eq(statistics.median(float(u['cpu'])for u in p),h['median'])
    def total(m):return sum(float(t['median'])for t in ts if t['mode']==m)
    print(tag,'C2',round(100*total('C2')/total('Current'),3))
if __name__=='__main__':
 if not __debug__:raise SystemExit('Run Python without -O')
 ledger.self_test();curve('pilot',['N1','C2']);curve('fullres',['C2']);extras()
 for info in ('bundle','bundleC2'):
    for archive in json.loads((D/(info+'.json')).read_text())['archives']:
        path=f.parent/archive['name']
        if path.exists():
            assert hashlib.sha256(path.read_bytes()).hexdigest()==archive['sha256']
            with zipfile.ZipFile(path)as z:assert len(z.namelist())==archive['files']and not z.testzip()
 extended=read('decode_rounds');more=read('decode_more')
 total=[dict(**r,batch='0')for r in extended]+more
 assert len(total)==576 and sum(int(t['md5'])for t in total)==1728
 med=read('decode_medians');assert len(med)==96
 for r in med:
     q=[v for v in total if all(v[x]==r[x]for x in ['mode','key','core','batch'])]
     assert len(q)==6 and all(sum(t['order']==i for t in q)==2 for i in '012')
     eq(statistics.median(float(t['cpu']) for t in q),r['cpu'])
 def summed(m):return sum(float(x['cpu'])for x in med if x['mode']==m)
 combined=read('decode_all')[-1]
 eq(100*summed('C2')/summed('Current'),combined['relative'])
 eq(100*summed('C2')/summed('C2off'),combined['relativeOff'])
 print('C2 decoding, all four batches',combined['relative'],combined['relativeOff'])
 for tag in ('pilot','fullres'):
     vals=read(tag+'_nal')
     for u in vals:
         eq(u['bits'],sum(int(u[v])for v in ['vcl','sps','pps','aps','rest']))
         if u['mode']!='Current':eq(u['dsps'],24)
 print('VERIFIED')
