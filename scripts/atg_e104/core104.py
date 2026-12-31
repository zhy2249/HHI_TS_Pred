from native104 import *
from inspect104 import profiles
from collections import defaultdict,Counter
phases=['Contract','Taps','Poles','Axis','Price','Deleted','Whole']
d=D/'atg_e104';top=M/'Core';trial=M/'Trails';fin=M/'Final'
ship=['K2','L1','L3','M1','M2','M4']
def add(folder,name,f):
    out=folder/name;out.parent.mkdir(exist_ok=True,parents=True)
    assert f.stat().st_size>0
    shutil.copyfile(f,out)
def seal(dest,inputs):
    files={str(f.relative_to(dest)):sha(f)for f in sorted(dest.rglob('*'))if f.is_file() and f.suffix in ['.csv','.json']and f.name!='catalog.json'}
    write(dest/'catalog.json',json.dumps(dict(phase='E10.4',inputs=inputs,sources=files),indent=1))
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
        for file in ['bounds.csv']:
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
        assert sha(path/'HHI/E104-SHA256SUMS')==anchor['pack']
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
    for name in ('abi.csv','bit_counts.csv'):add(top,'rom/'+name,R/'resource'/name)
    add(top,'coverage.csv',R/'fit/coverage.csv')
    for f in ['summary.csv','measure.csv']:
        add(top,'rom/e103_'+f,M3/'Core/rom'/f)
        add(top,'rom/e102_'+f,M2/'Core/rom'/f)
    for s in profiles:
        for file in (R/'map'/s).glob('*'):
            if file.suffix in ('.csv','.json'):add(top,'maps/'+s+'/'+file.name,file)
    fields='scope name case title category start frames qp rate_kbps bits sha256 psnr_y_db psnr_u_db psnr_v_db'.split()
    sample=[{k:x[k]for k in fields}for x in computed if x['scope']=='CE32']
    ref={x['case']:x for x in sample if x['name']=='Current'}
    old=[]
    for x in rows(M3/'Core/compare_points.csv'):
        if x['name']=='Current':
            assert x==ref[x['case']],(x,ref[x['case']])
        elif x['name']in ['E2','W1','C1','D1','E4.1','E85-H','E85-M','A0-NT','E10.1-E2']:
            assert x['scope']=='CE32'and x['case']in ref
            old.append({k:x[k]for k in fields})
    h=[x for x in old if x["name"]=="E85-H"];assert len(h)==8
    extra={x["case"]for x in h}
    summarize([x for x in sample if x['case']in extra and x["name"]in ['Current','L1','M4','K2']]+h,top/'partial',[(m,'E85-H')for m in ['L1','M4','K2']])
    old=[x for x in old if x['name']!='E85-H']
    assert len(old)==8*28 and len({(x['case'],x['name'])for x in old})==8*28
    edges=[(t,a)for t in profiles for a in ('W1','E2')]
    edges+=[(t,a)for t in ship for a in ('C1','D1')]
    edges+=[('K1','J1'),('M2','K2'),('M4','L1'),('L1','K3'),('L2','L3'),('M1','L2'),('M2','L3')]
    summarize(sample+old,top/'compare',edges)
    older=[x for p in (M2,M3)for x in rows(p/'Core/families.csv') if x['version']in (['W1']if p==M2 else ['C1','D1','E2'])]
    assert len(older)==80
    dump(top/'prior_families.csv',older)
    tap=[]
    for sc,k,n,p in sources(PRIMARY):
        q=json.loads((R/'quad/trace'/k/'result.json').read_text())
        assert q['src']==sha(p/'input.bin')and q['frames']==n and q['pair'].endswith(sha(T/'taps.inc'))
        for i,h in enumerate(q['hashes']):assert sha(R/'quad/trace'/k/f'{i}.nodes')==h
        for j,(equal,absdiff,nodes)in enumerate(q['stats']):
            tap.append(dict(case=k,nodes=q['points'],other=q['contacts'],other_per_node=q['contacts']/q['points'],axis=j,sampled=nodes,same=equal,abs_delta=absdiff))
    dump(top/'contacts.csv',tap)
    add(top,'menu_options.csv',R/'Menu/options.csv')
    for t in ['gain','turn','light','rank','pace','unit','tiny']:add(top,'choices/'+t+'.csv',R/'Price'/t/'origin.csv')
    print('primary',len(computed),len(old),flush=True)
def confirm():
    for loc,label in [('transferB','ClassB'),('cross','cross')]:
        base=R/loc
        a=rows(base/'points.csv');checks=rows(base/'decoded.csv')
        index={(x['case'],x['name']):x for x in a}
        assert len(a)==(108 if label=='ClassB'else 72)
        assert len(checks)==8*len(a)//9
        for q in checks:
            x=index[q['case'],q['tag']]
            assert x['sha256']==q['input'] and q['samples']==q['current']and q['md5']==x['frames']
        summarize(a,top/label,[(t,m)for t in ship for m in ['W1','E2']])
        for f in ['decoded.csv','seal.json']:add(top,label+'_'+f,base/f)
        if label=='cross':
            for z in rows(R/'independent/L1_points.csv'):
                x=index[z['case'],z['name']]
                assert x['sha256']==z['sha256'] and x['bits']==z['bits']and z['recon']==z['encoder_recon']==z['decoder_recon']
    add(top,'WPP_Tile.csv',R/'segments/test.csv')
    seal(top,dict(cases=sha(R/'cases.csv'),baseline=sha(R/'identity.json'),model=sha(R/'independent/freeze_L1.json')))
def feedback():
    pay=M/'RDO'
    add(pay,'shadow.csv',R/'price/J1R1-main.shadow.csv')
    for m in (1,2,3):
        add(pay,'checks_'+str(m)+'.csv',R/f'price/J1R{m}-main.check.csv')
    pts=rows(R/'price/J1R2-main.points.csv')
    a=[x for x in pts if x['name']in ('Current','J1')]
    assert a==[x for x in rows(R/'price/J1R3-main.points.csv')if x['name']in ('Current','J1')]
    pts.extend(x for x in rows(R/'price/J1R3-main.points.csv')if x['name']=='J1R3')
    assert len(pts)==32
    index={(x['title'],x['name'],int(x['qp'])):x for x in pts}
    curves=[];means=[];frames=[]
    for r,t in [('Current','J1'),('Current','J1R2'),('Current','J1R3'),('J1','J1R2'),('J1','J1R3'),('J1R2','J1R3')]:
        group=[curve(index,s,r,t)for s in ('RaceHorsesC','FourPeople')]
        for x in group:x['category']='C'if x['title']=='RaceHorsesC'else'E'
        curves+=group
        for cat in ('C','E','CE'):
            sub=[x for x in group if cat=='CE'or x['category']==cat]
            means.append(dict(scope='main',category=cat,method=t,reference=r,sequences=len(sub),wins=sum(x['bd_611_pct']<0 for x in sub),**{f:stat.mean(x[f]for x in sub)for f in BD}))
    for m in (1,2,3):
        for log in sorted((R/f'price/J1R{m}').glob('*/verified.json')):
            x=json.loads(log.read_text());v=log.parent
            assert x['md5']==3 and x['recon']==x['encoder_recon']==x['decoder_recon'] and x['sha256']==sha(v/'stream.bin')
            assert x['encoder']==sha(checkapp('J1','EncoderApp')) and x['decoder']==sha(checkapp('J1'))
            _,k,n,ref=at(x['case'])
            captures=json.loads((ref/'ready.json').read_text())['md5']
            old=ref/'encode.log'
            log0=(v/'encoder.log').read_text()
            assert f'split pricing={m}\n'in log0
            bits=re.findall(r'^POC\s+(\d+).*?QP\s+(-?\d+)\s+\)\s+(\d+) bits',log0,re.M)
            assert len(bits)==3 and sum(int(b[-1])for b in bits)==x['bits']
            for i,(poc,q,b) in enumerate(bits):
                frames.append(dict(case=k,policy=m,poc=poc,qp=q,bits=b,md5=x['frame_md5'][i],base_md5=captures[i],equal=int(x['frame_md5'][i]==captures[i]),recon=x['recon'],stream=x['sha256'],encoder=x['encoder'],decoder=x['decoder'],log=sha(v/'encoder.log')))
    assert len(frames)==54
    for name,z in [('curves',curves),('points',pts),('means',means),('frames',frames)]:dump(pay/(name+'.csv'),z)
    seal(pay,dict(source=sha(R/'versions/J1/identity.json'),sample=sha(R/'cases.csv')))
def native():
    v=R/'independent'
    pts=rows(v/'L1_points.csv')
    assert len(pts)==16
    fields='scope case title category start frames qp name bits file_bits sha256 rate_kbps psnr_y_db psnr_u_db psnr_v_db samples encoder decoder recon md5 check status'.split()
    a=[{j:x[j]for j in fields}for x in pts]
    summarize(a,fin/'native')
    for f in ['scope.json','freeze_L1.json']:add(fin,'native_'+f,v/f)
    add(fin,'off_proof.json',R/'off/proof.json')
def wait(paths):
    for _ in range(2400):
        if all((R/f).exists()for f in paths):return
        time.sleep(2)
    raise RuntimeError(paths)
def allsets():
    wait(['rom/measure.csv','M4/decoded.csv'])
    measure();sync()
    wait(['Deleted/extra/means.csv','Whole/extra/means.csv'])
    screening();sync()
    wait(['price/J1R3-main.curves.csv'])
    feedback();sync()
    wait(['independent/L1_curves.csv','cross/decoded.csv','transferB/decoded.csv','segments/test.csv'])
    native();confirm();sync()
    print('all point sets checked')
if __name__=='__main__':allsets()

