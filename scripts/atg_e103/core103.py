from native103 import *
from inspect103 import profiles
from collections import defaultdict,Counter
phases=['Width','Catalog','Repeat','Direction','Renew','Joint','Flow','Precision','Visible','Strict','Turn','Chord','Selective','Near']
d=D/'atg_e103';top=M/'Core';trial=M/'Trails';fin=M/'Final'
ship=['C1','D1','D2','D3','D4','E1','E2']
def add(folder,name,f):
    out=folder/name;out.parent.mkdir(exist_ok=True,parents=True)
    assert f.stat().st_size>0
    shutil.copyfile(f,out)
def seal(dest,inputs):
    files={str(f.relative_to(dest)):sha(f)for f in sorted(dest.rglob('*'))if f.is_file() and f.suffix in ['.csv','.json']and f.name!='catalog.json'}
    write(dest/'catalog.json',json.dumps(dict(phase='E10.3',inputs=inputs,sources=files),indent=1))
def summarize(points,fn,pairs=None):
    for v in points:
        assert len(v['sha256'])==64
    curves=[];means=[];subs=[]
    for label in sorted({v['scope']for v in points}):
        sample=[v for v in points if v['scope']==label]
        table={(v['title'],v['name'],int(v['qp'])):v for v in sample}
        assert len(table)==len(sample)
        roster=sorted({v['name']for v in sample if v['name']!='Current'})
        compare=[(k,'Current')for k in roster]
        if pairs:compare+=pairs
        for m,b in compare:
            seq=[]
            for title in sorted({x[0]for x in table}):
                if (title,m,22)not in table or (title,b,22)not in table:continue
                for q in (22,27,32,37):
                    u,v=table[title,m,q],table[title,b,q]
                    for key in ['case','start','frames','psnr_y_db','psnr_u_db','psnr_v_db']:
                        assert str(u[key])==str(v[key]),(title,key,m,b,u[key],v[key])
                a=curve(table,title,b,m);a['category']=table[title,m,22]['category']
                assert a['gap']<1.e-8
                curves.append(a);seq.append(a)
                if b=='Current':
                    for q in [22,27,32,37]:subs.append(dict(curve(table,title,b,m,q),replaced=q))
            cat=sorted({v['category']for v in seq})
            for t in cat+(['CE']if set(cat).issubset({'C','E'})else[]):
                s=[x for x in seq if t=='CE'or x['category']==t]
                if not s:continue
                means.append(dict(scope=label,category=t,method=m,reference=b,sequences=len(s),wins=sum(x['bd_611_pct']<0 for x in s),**{f:stat.mean(x[f]for x in s)for f in BD}))
    for name,data in [('points',points),('curves',curves),('means',means),('qp',subs)]:
        dump(fn.parent/(fn.name+'_'+name+'.csv'),data)
def screening():
    digest={}
    for z in phases:
        p=R/z
        for f in ['points','curves','means','qp','segments']:
            a=[]
            for sub in ['dev','ce','extra']:
                if z=='T0' and sub=='extra':continue
                a+=rows(p/sub/(f+'.csv'))
            dump(trial/z/(f+'.csv'),a)
        if z!='T0':digest[z]=sha(p/'plan.json')
        for file in ['estimates.csv','policies.csv','budget.csv','policy.csv','budget.json']:
            if (p/file).exists():add(trial,z+'/'+file,p/file)
    for v in ['cases.csv','identity.json']:add(trial,v,R/v)
    seal(trial,digest)
def measure():
    computed=[];heads=[];packs=[];hist=[];families=[]
    for i,t in enumerate(profiles):
        info=json.loads((R/t/'version.json').read_text())
        key=info['model'];parent=R/info['phase']
        path=R/'versions'/t
        anchor=json.loads((path/'identity.json').read_text())
        assert sha(path/'HHI/E103-SHA256SUMS')==anchor['pack']
        checks={x['case']:x for x in rows(R/t/'decoded.csv')};assert len(checks)==48
        assert sum(int(x['frames'])for x in checks.values())==1072
        assert all(x['samples']==x['current']and x['md5']==x['frames']and x['decoder']==sha(checkapp(t))for x in list(checks.values())[:1])
        assert all(x['samples']==x['current']and x['md5']==x['frames']and x['decoder']==anchor['apps']['DecoderApp']for x in checks.values())
        add(top,t+'_decoded.csv',R/t/'decoded.csv')
        packs.append(dict(version=t,phase=info['phase'],model=key,identity=hex(info['sps']),route=info['route'],design=info['design'],strict=int(info['design']in ('C','E')or info.get('strict',False)),root_sha=anchor['pack'],**anchor['apps']))
        for sub in ['ce','dev','extra']:
            for x in rows(parent/sub/'points.csv'):
                if x['name']==key:
                    assert checks[x['case']]['input']==x['sha256']
                    x.update(name=t,status='replay_decoded')
                elif x['name']!='Current'or i:continue
                computed.append(x)
            for x in rows(parent/sub/'segments.csv'):
                if x['name']==key:
                    assert int(x['first_delta'])+int(x['later_delta'])==int(x['overall_delta'])
                    heads.append(dict(x,name=t))
        ledger=defaultdict(lambda:[0,0,0,0.])
        for sc,k,n,p in sources(PRIMARY):
            for x in rows(parent/'priced'/k/'families.csv'):
                if x['method']!=key:continue
                a=ledger[int(x['syntax'])]
                for j,e in enumerate(['events','changes','conditions','price']):a[j]+=float(x[e])if j==3 else int(x[e])
            rows0=[x for x in rows(parent/'priced'/k/'complete.csv')if x['method']==key]
            assert len(rows0)==n
            total=sum(int(v['reg'])for v in rows0)
            hist.append(dict(version=t,case=k,regular=total,ep=sum(int(v['ep'])for v in rows0),changed=sum(int(v['changed'])for v in rows0),packets=sum(int(v['tests'])for v in rows0)//5,price=sum(float(v['price'])for v in rows0)))
        for g,(n,h,c,pr)in sorted(ledger.items()):families.append(dict(version=t,group=g,events=n,changed=h,packets=c//5,price=pr))
    assert len(computed)==48*(1+len(profiles))
    summarize(computed,top/'primary')
    for f,x in [('registry',packs),('families',families),('traffic',hist),('segments',heads)]:dump(top/(f+'.csv'),x)
    for p in sorted((R/'rom').glob('*.csv')):add(top,'rom/'+p.name,p)
    add(top,'finite.csv',R/'Chord/finite.csv')
    add(top,'shadow.csv',R/'maths/shadow.csv')
    add(top,'coverage.csv',R/'fit/coverage.csv')
    add(top,'w1_logic.csv',M2/'Core/rom/summary.csv')
    add(top,'w1_software.csv',M2/'Core/rom/measure.csv')
    for s in ['W1','U2',*profiles]:
        for file in (R/'map'/s).glob('*'):
            if file.suffix in ('.csv','.json'):add(top,'maps/'+s+'/'+file.name,file)
    for file in ('lean.txt','numerical.json'):add(top,file,R/'maths'/file)
    # Compare on raw common windows. Never subtract average BD rates.
    fields=['scope','name','case','title','category','start','frames','qp','rate_kbps','bits','sha256','psnr_y_db','psnr_u_db','psnr_v_db']
    cohort=[{k:x[k]for k in fields}for x in computed if x['scope']=='CE32'and x['name']in ['Current',*ship]]
    idx={x['case']:x for x in cohort if x['name']=='Current'}
    old=[]
    for file in ['primary_points','compare_points']:
        for x in rows(M2/'Core'/(file+'.csv')):
            if x['scope']!='CE32':continue
            if x['name']=='Current':
                assert x['sha256']==idx[x['case']]['sha256'];continue
            if file=='primary_points'and x['name']not in ['W1','U2','V3','V2']:continue
            if file=='compare_points'and x['name']not in ['E2','E85-H','E85-M','E4.1','A0-NT']:continue
            if x['name']=='E2':x['name']='E10.1-E2'
            assert x['case']in idx
            x.update(scope='CE32',category=idx[x['case']]['category'])
            old.append({k:x[k]for k in fields})
    summarize(cohort+old,top/'compare',[(a,b)for a in ship for b in sorted({q['name']for q in old})]+[('C1','D1'),('D1','D2'),('E1','D3')])
    b=rows(R/'transferB/points.csv');tags={k['model']:k['version']for k in packs if k['version'] in ship and k['version'] in ('C1','D1','D2','D3','D4')}
    for x in b:
        if x['name']!='Current':x['name']=tags[x['name']]
    summarize(b,top/'ClassB')
    for f in ['decoded.csv','seal.json']:add(top,'ClassB_'+f,R/'transferB'/f)
    add(top,'WPP_Tile.csv',R/'segments/test.csv')
    seal(top,dict(cases=sha(R/'cases.csv'),frozen=sha(R/'identity.json')))
    print('primary records',len(computed),'stress',len(hist));sync()
if __name__=='__main__':
    screening()
    measure()


