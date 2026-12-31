from cohort import *
from collections import defaultdict
from native101 import checkapp
import math, re,functools
d=D/'atg_e101'
d.mkdir(parents=True,exist_ok=True);M.mkdir(parents=True,exist_ok=True)
def pct(x,n=4):return f'{float(x):+.{n}f}%'.replace('-','−')
def val(x):return '|'.join(pct(x[k],5) for k in BD)
def check(row,expected):
    for f in BD:assert abs(float(row[f])-float(expected[f]))<1.e-8,(f,row,expected)
def combine(tag,part,native=True):
    sub=M/part;root=R/tag
    parts=['']if tag in ('history','controls')else ['ce','dev','extra']
    book={}
    for col in ['points','means','curves','qp','segments']:
        book[col]=[x for p in parts for x in rows(root/p/(col+'.csv'))]
    if native:
        done=rows(root/'decoded.csv')
        assert len({(r['case'],r.get('method','E4.1'))for r in done})==len(done)
        y={(r['case'],r.get('method','E4.1')):r for r in done}
        for p in book['points']:
            if p['name']=='Current':continue
            key=p['case'],p['name'];r=y.get(key)
            if p['scope']=='CE32':assert r,key
            if r:
                assert r.get('input',r.get('stream'))==p['sha256']and r['md5']==p['frames']
                if tag!='history':assert r['current']==r['samples'] and appsha(tag)==r['decoder']
                p['status']='replay_decoded'
        dump(sub/(tag+'_decoded.csv'),done)
    for key,rr in book.items():dump(sub/(tag+'_'+key+'.csv'),rr)
    for scope in {x['scope']for x in book['points']}:
        a=[x for x in book['points']if x['scope']==scope]
        t={(x['title'],x['name'],int(x['qp'])):x for x in a};assert len(t)==len(a)
        for row in a:
            ref=t[row['title'],'Current',int(row['qp'])]
            assert row['current_bits']==ref['bits'] and all(row['psnr_'+c+'_db']==ref['psnr_'+c+'_db'] for c in 'yuv')
            assert abs(float(row['rate_kbps'])/float(ref['rate_kbps'])-int(row['bits'])/int(ref['bits']))<1.e-10
        seg=[x for x in book['segments']if x['scope']==scope]
        for x in seg:
            assert int(x['first_delta'])+int(x['later_delta'])==int(x['overall_delta'])
        for v in book['curves']+book['qp']:
            if v['scope']==scope:
                r=curve(t,v['title'],v['reference'],v['method'],int(v['replaced'])if 'replaced'in v else None)
                check(v,r);assert r['gap']<1.e-8
        for v in book['means']:
            if v['scope']==scope:
                z=[x for x in book['curves']if x['scope']==scope and x['method']==v['method']and v['category']in (x['category'],'CE')]
                assert len(z)==int(v['sequences'])and sum(float(y['bd_611_pct'])<0 for y in z)==int(v['wins'])
                check(v,{f:stat.mean(float(x[f])for x in z) for f in BD})
    print(tag,len(book['points']),len(book['curves']),len(book['qp']),'curves recomputed')
    return book
@functools.lru_cache(None)
def appsha(tag):
    return sha(R/'versions'/tag/'DecoderApp')
def pricing(tag,part):
    agg=defaultdict(lambda:[0,0,0,0.])
    for sc,k,n,p in sources(PRIMARY):
        for row in rows(R/tag/'priced'/k/'families.csv'):
            i=row['method'],int(row['syntax']),int(row['frame'])==0
            a=agg[i];a[0]+=int(row['events']);a[1]+=int(row['changes']);a[2]+=int(row['conditions']);a[3]+=float(row['price'])
    out=[dict(method=k[0],family=k[1],first=int(k[2]),events=v[0],changes=v[1],tests=v[2],price_bits=v[3])for k,v in sorted(agg.items())]
    dump(M/part/(tag+'_families.csv'),out)
def files(part,src,prefix,names):
    for name in names:
        f=src/name
        target=M/part/(prefix+name.replace('/','_'))
        if f.is_file():shutil.copyfile(f,target)
        else:raise ValueError(str(f))
def insert(path,head,text):
    s=path.read_text();line='<!-- E101 '+head+' -->'
    if line in s:
        s=s[:s.index(line)]+textblock(head,text)+s[s.index(line,s.index(line)+len(line))+len(line):]
    else:
        i=s.index('\n## ')+1
        s=s[:i]+textblock(head,text)+'\n\n'+s[i:]
    write(path,s)
def textblock(head,text):
    line='<!-- E101 '+head+' -->';return line+'\n'+text.strip()+'\n'+line

from inspect101 import profiles
from collections import Counter
part='Core';dir0=M/part;dir0.mkdir(parents=True,exist_ok=True)
tags=['A','Adapt','B','C','D','E','F','G']
methods={'A1':('A','pair'),'C1':('C','strong'),'D1':('D','edge'),'E1':('E','history'),'E2':('E','carry'),'F1':('F','width'),'F2':('F','compact'),'G1':('G','width')}
def allbooks():
    self_test()
    for label,(g,k)in methods.items():
        assert len(rows(R/label/'decoded.csv'))==48 and len(rows(R/label/'smoke.csv'))==2
        checks=rows(R/label/'decoded.csv')
        assert all(v['samples']==v['current'] and v['md5']==v['frames']and v['decoder']==appsha(label)for v in checks)
        dump(dir0/(label+'_decoded.csv'),checks)
        files(part,R/'versions'/label,label+'_',['identity.json'])
    combined=[];audit=[];point=[];qp=[];raw=[];bySyntax=[];groups=[];timeby=[]
    for group in tags:
        src=combine(group,part,False)
        pricing(group,part)
        files(part,R/group,group+'_',['spec.json'])
        if (R/group/'weights.json').is_file():files(part,R/group,group+'_',['weights.json'])
        for label,(g,k)in methods.items():
            if g!=group:continue
            checked={x['case']:x for x in rows(R/label/'decoded.csv')}
            for p in src['points']:
                if p['name']==k:
                    c=checked[p['case']]
                    assert c['method']==k and c['input']==p['sha256']and sha(R/g/'streams'/k/p['case']/'stream.bin')==c['input']
                    p['status']='replay_decoded';point.append(dict(p,name=label))
                if group=='A'and p['name']=='Current':point.append(p)
            for m in src['means']:
                if m['method']==k:combined.append(dict(m,method=label))
            for m in src['curves']:
                if m['method']==k:audit.append(dict(m,method=label))
            for m in src['qp']:
                if m['method']==k:qp.append(dict(m,method=label))
            for m in rows(dir0/(g+'_families.csv')):
                if m['method']==k:bySyntax.append(dict(m,method=label))
        dump(dir0/(group+'_points.csv'),src['points'])
        groups.extend(dict(phase=group,**x)for x in src['means']if x['scope']=='CE32'and x['category']=='CE')
    assert len(point)==432 and len(audit)==96 and len(qp)==384
    for label in methods:
        for q in ['22','27','32','37']:
            q0=[p for p in point if p['name']==label and p['qp']==q and p['scope']=='CE32']
            assert len(q0)==7
            v=[100*(int(p['bits'])/int(p['current_bits'])-1)for p in q0]
            raw.append(dict(model=label,qp=q,rate_mean=stat.mean(v),wins=sum(p<0 for p in v),best=min(v),worst=max(v)))
    for f,z in [('summary',groups),('rates',raw),('primary_means',combined),('primary_titles',audit),('primary_points',point),('primary_qp',qp),('syntax',bySyntax)]:dump(dir0/(f+'.csv'),z)
    for f in ['D/menu.csv','D/adaptfit.csv','B/modes.csv','B/menus.csv','B/envelope.csv','fit/coverage.csv','cases.csv','identity.json','lean.txt','mathtest.txt','rom/measure.csv','rom/summary.csv']:
        files(part,R,'',[f])
    for t in methods:
        assert sha(R/'versions'/t/'HHI/source/Lib/CommonLib/Contexts.inl')==json.loads((R/'identity.json').read_text())['contexts']
    controls(point)
    Btest()
    return groups,combined,audit,bySyntax
def controls(point):
    legacy=OLD/'docs/experiments/results/atg_e9_20261217/part11/s17_points.csv'
    e85=W.parents[1]/'atg-e85-model/HHI_TS_pred/docs/experiments/results/atg_e85_20261216/history_points.csv'
    entries=[('E4.1',M10/'A0/history_points.csv','E4.1'),('E85-H',e85,'E85-H'),('E85-M',legacy,'E85-M'),('A0-NT',M10/'A0/A0_points.csv','PHSFAK'),('U3-syntax',M10/'Study/U3_points.csv','syntax'),('U3p-deep',M10/'Study/U3_points.csv','deep')]
    a={(p['title'],p['name'],int(p['qp'])):p for p in point if p['scope']=='CE32'}
    curves=[];means=[];kept=[]
    for label,path,name in entries:
        pts=rows(path);valid={p['case']:p for p in pts if p['name']=='Current'}
        titles=set()
        for x in pts:
            if x['name']!=name or x['scope']not in ('history','CE32'):continue
            key=x['title'];q=int(x['qp'])
            y=a[key,'Current',q]
            assert x['case']==y['case']and valid[x['case']]['sha256']==y['sha256']
            assert all(abs(float(x[k])-float(y[k]))<1.e-8 for k in ['psnr_y_db','psnr_u_db','psnr_v_db','frames','start'])
            v=dict(x,scope='CE32',name=label)
            a[key,label,q]=v;titles.add(key)
            kept.append({f:v[f]for f in ['name','case','title','start','frames','qp','rate_kbps','bits','sha256','psnr_y_db','psnr_u_db','psnr_v_db']})
        assert len(titles)==(2 if label=='E85-H'else 7),label
        for ref,exp in [('Current',label)]+[(label,k)for k in methods]:
            lines=[curve(a,t,ref,exp)for t in sorted(titles)]
            assert all(v['gap']<1e-8 for v in lines);curves+=lines
            means.append(dict(reference=ref,method=exp,titles=len(lines),wins=sum(v['bd_611_pct']<0 for v in lines),**{f:stat.mean(v[f]for v in lines)for f in BD}))
    for ref,exp in [('C1','E1'),('D1','E2'),('E1','F1'),('F1','G1'),('D1','G1'),('D1','C1'),('E2','F2')]:
        lines=[curve(a,t,ref,exp)for t in TITLES];curves+=lines
        means.append(dict(reference=ref,method=exp,titles=len(lines),wins=sum(v['bd_611_pct']<0 for v in lines),**{f:stat.mean(v[f]for v in lines)for f in BD}))
    dump(dir0/'legacy.csv',kept);dump(dir0/'direct_titles.csv',curves);dump(dir0/'direct.csv',means)
def Btest():
    files(part,R/'transferB','ClassB_',['seal.json','points.csv','decoded.csv','curves.csv'])
    p=rows(dir0/'ClassB_points.csv');t=rows(dir0/'ClassB_curves.csv')
    db=rows(dir0/'ClassB_decoded.csv')
    assert len(db)==48 and all(q['samples']==q['current']and q['frames']==q['md5']for q in db)
    out=[]
    for scope in ['B3','B8']:
        z={(x['title'],x['name'],int(x['qp'])):x for x in p if x['scope']==scope}
        for label in ['C1','D1','E1','E2']:
            key=methods[label][1]
            group=[r for r in t if r['scope']==scope and r['method']==key]
            assert len(group)==(2 if scope=='B3'else 1)
            for x in group:check(x,curve(z,x['title'],'Current',key))
            out.append(dict(scope=scope,method=label,n=len(group),**{f:stat.mean(float(y[f])for y in group)for f in BD}))
    dump(dir0/'ClassB_means.csv',out)
def index(batch,intro):
    area=M/batch
    txt=[f'|[{v.name}]({v.name})|{sum(1 for _ in v.open())-1}|'for v in sorted(area.glob('*.csv'))]
    write(area/'README.md',intro.strip()+'\n\n|文件|行数|\n|---|---:|\n'+'\n'.join(txt)+'\n')
    z=dict(experiment='ATG E10.1',group=batch,config='LB_HIGH',QPs=[22,27,32,37],anchor='e25ebd60e3df3680aa1dcb394b9f1078ea0d84da',metrics='ts_results_ledger.sequence_result, 6:1:1',sources={v.name:sha(v)for v in sorted(area.iterdir())if v.is_file()and v.name!='catalog.json'})
    write(area/'catalog.json',json.dumps(z,indent=1)+'\n')
if __name__=='__main__':
    groups,q,cv,sy=allbooks()
    print(len(cv),'comparisons',len(groups),'arms')
    for x in rows(dir0/'direct.csv'):
        if x['reference']=='Current'or x['method']=='E2':print(x['reference'],x['method'],x['titles'],pct(x['bd_611_pct']))
    sync()
