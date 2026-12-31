from transfer import *
import feedback4 as fb
from allcurves import app
from arch import deliver
folder=U/'docs/experiments'
paper=folder/'atg_tq5';db=folder/'results/atg_tq5'
def pct(n):return ('%+.5f'%float(n))+'%'
def table(h,body):
 return '\n'.join('| '+' | '.join(map(str,row))+' |'for row in [h,['---']*len(h),*body])
def ct(info):
 return table(['窗口','方法','对照','Y','U','V','6:1:1'],[[r['window'],r['model'],r['ref'],*[pct(r[c])for c in ledger.BD]]for r in info])
def setup(full=True):
 rows=[];sums=[];curves=[];qps=[];qsums=[];fingerprints=[]
 for scope,name in [('LB32',''),('LB32','F4_'),('LB3','short_')]+([('LB3','ablation_')]if full else[]):
    p0=csvread(V/(name+'points.csv'));c0=csvread(V/(name+'curves.csv'));q0=csvread(V/(name+'qps.csv'))
    assert len(p0)==len(q0)==4*len(c0)and all(i['status']=='complete'and int(i['measured_points'])==4 for i in c0)
    assert all(t['status']=='calculated'for t in q0)
    assert all(float(t['max_vba_gap_pp'])<1.e-8 for t in c0+q0)
    def extend(a):
        return [dict(window=scope,file=name+'points.csv',**r)for r in a]
    rows+=extend(p0);curves+=extend(c0);qps+=extend(q0)
    for a,b in dict.fromkeys((r['model'],r['ref']) for r in c0):
        points=[r for r in p0 if r['model']==a and r['ref']==b]
        for q,z in [(0,c0)]+[(t,q0)for t in old.qps]:
            entries=[r for r in z if r['model']==a and r['ref']==b and (not q or int(r['qp'])==q)]
            assert len(entries)==2
            aggregate=dict(window=scope,model=a,ref=b,**{c:st.mean(float(t[c])for t in entries)for c in ledger.BD})
            if q:qsums.append(dict(aggregate,qp=q))
            else:sums.append(aggregate)
        assert len(points)==len({t['key']for t in points})==8
        fingerprints.append(dict(window=scope,model=a,ref=b,source=name+'points.csv',frames=32 if scope=='LB32'else 3,points=8,titles='PartyScene+KristenAndSara'if scope=='LB32'else'RaceHorsesC+FourPeople',start='320+448'if scope=='LB32'else'160+448',kind='native feedback'if any(t in a+b for t in ('F3','F5'))else 'fixed decisions, native output',status='complete'))
 for n,a in [('paired_points',rows),('paired_curves',curves),('qp_diagnostic',qps),('summary',sums),('qp_average',qsums),('catalog',fingerprints)]:write(V/(n+'.csv'),a)
 return sums
def inputs():
 identities=[]
 for k in fb.cases():
    t=fb.info(k);z=t['width']*t['height']*3//2
    with t['src'].open('rb')as fp:fp.seek(z*t['offset']);base=hashlib.sha256(fp.read(3*z)).hexdigest()
    assert base==load(old.E/'local'/k/'record.json')['raw']
    identities.append(dict(key=k,title=t['title'],n=3,qp=t['qp'],raw=base,config=sha(root(3,3)/'cfg/encoder_lowdelay_nx2High.cfg'),sequence=sha(root(3,3)/'cfg/per-sequence'/P(t['title']+'.cfg')),anchor=sha(t['stream']),baseline=sha(wdir(k,3)/'stream.bin'),ref_reconstruction=sha(wdir(k,0)/'rec.yuv')))
 for k in keys:
    m=meta(k);a=m['anchor'];identities.append(dict(key=k,title=m['title'],n=32,qp=m['qp'],raw=a['raw'],config=a['config_sha'],sequence=a['seq_sha'],anchor=a['stream'],baseline=sha(oldfile(k,3)),ref_reconstruction=a['rec']))
 write(V/'anchor.csv',identities)
def logrow(file,key,text):
 p=folder/file;s=p.read_text()
 if 'atg_tq5/' in s:return
 assert s.count(key)==1,(file,key,s.count(key))
 synced(p,s.replace(key,text.strip()+'\n\n'+key))
def verify_base():
 assert len(csvread('short_checks.csv'))==18 and all(r['mismatch']=='0'and r['base']==r['rate']for r in csvread('short_checks.csv'))
 assert len(csvread('signals.csv'))==48 and all(r['header_vs_m1']=='0' for r in csvread('signals.csv'))
 assert all(r['group']=='3'and r['rule']=='1' and r['hashes']=='32'for r in csvread('published.csv'))
 assert sha(V/'rules.md')=='0d3f6a42f46839d3530b26a884d7ef8289bc3b366941c6b4ca6bed2ad07a0b38'
 pkg=load('versions.json')
 for r in pkg['packages']:assert sha(U.parent/r['name'])==r['sha256']
 for q in csvread('checked.csv'):
    assert q['from_archive']=='True'and q['output']==sha(V/'loop'/q['key']/'dec.yuv')
 for r in csvread('changes.csv'):
    assert sha(V/'final/HHI'/r['path'])==r['new']and sha(Z/'clean/HHI'/r['path'])==r['old']
 assert len(csvread('published.csv'))==len(csvread('checked.csv'))==8
 print('base/release OK')
def costs():
 source=csvread('cost.csv');out=[]
 for g,e in variants:
    group=lambda a,b:[float(r['seconds']) for r in source if int(r['group'])==a and int(r['rule'])==b]
    a=group(g,e);assert len(a)==4
    out.append(dict(group=g,rule=e,seconds=sum(a),points=len(a),vs_current=sum(a)/sum(group(0,0))*100,vs_entropy=sum(a)/sum(group(g,0))*100))
 write(V/'cost_summary.csv',out)
if __name__=='__main__':
 verify_base()
 inputs();costs();print(ct(setup('all'in sys.argv)))
