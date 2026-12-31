from core103 import *
import itertools
def startup():
    checks={}
    for path in ('off/proof.json','fromzip/ready.json','resource/abi.csv','resource/compile.json','independent/scope.json','independent/freeze_D1.json','independent/freeze_C1.json','independent/D1_supplement.json'):
        add(fin,path.replace('/','_'),R/path)
    for t in ['D1','C1','D3']:
        k='lowdelay_RaceHorsesC_s224_f3_q37';p=R/t/'native/emission'/k
        h=json.loads((p/'verified.json').read_text())
        assert h['encoder']==sha(checkapp(t,'EncoderApp')) and h['input']==sha(p/'stream.bin') and h['samples']==baseline()[k]
        assert h['input']==next(x['sha256']for x in rows(top/'primary_points.csv')if x['case']==k and x['name']==t)
        checks[t]=h
    write(fin/'emissions.json',json.dumps(checks,indent=1))
    pure={}
    for opt in ['C1','D1']:
        raw=rows(R/'independent'/(opt+'_points.csv'))
        assert len(raw)==16
        for x in raw:
            case=x['case'];name=x['name'];f=R/'independent'/name/case
            assert x['recon']==x['encoder_recon']==x['decoder_recon']==json.loads((R/'independent/Current'/case/'verified.json').read_text())['recon']
            assert x['sha256']==sha(f/'stream.bin') and int(x['bits'])==count((f/'stream.bin').read_bytes())
            assert len(re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',(f/'decoder.log').read_text()))==3
            if (name,case) in pure:assert pure[name,case]==x
            pure[name,case]=x
    assert len(pure)==24
    xmap={(x['name'],x['case']):x for x in rows(R/'cross/cross_points.csv')}
    assert len(xmap)==32
    for k,v in pure.items():
        assert v['sha256']==xmap[k]['sha256']and v['bits']==xmap[k]['bits'],(k,v['sha256'],xmap[k]['sha256'])
    evidence=[]
    for (name,k),x in xmap.items():
        if name=='Current':continue
        rec=json.loads((R/'cross/decoded'/name/k/'receipt.json').read_text())
        assert rec['samples']==pure['Current',k]['recon'] and rec['input']==x['sha256'] and rec['md5']==3
        evidence.append(dict(name=name,**rec))
    dump(fin/'cross_decoded.csv',evidence)
    for f in (R/'cross').glob('cross_*.csv'):add(fin,f.name,f)
    summarize(list(pure.values()),fin/'native',[('D1','C1')])
    meta=json.loads((fin/'resource_compile.json').read_text())
    assert len({tuple(v)for v in meta.values()})==1
    for tag in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:
        bb=json.loads((fin/'fromzip_ready.json').read_text())[tag]
        assert sha(R/'fromzip/HHI/bin/release'/tag)==bb['built'] and sha(checkapp('C1',tag))==bb['frozen']
    for tag in ['off','identity']:
        s=(R/'off'/(tag+'.log')).read_text()
        assert 'unknown E10.'in s or 'requires E10.'in s
    for k in ['lowdelay_RaceHorsesC_s224_f3_q37','LB_FourPeople_s96_f32_q22']:
        x=json.loads((R/'off'/k/'receipt.json').read_text());assert x['samples']==baseline()[k]
        add(fin,'off_'+k+'.json',R/'off'/k/'receipt.json')
    seg=rows(top/'WPP_Tile.csv');assert len(seg)==12
    for mode in ('wpp','tile'):
        entries=[x for x in seg if x['case']==mode]
        assert len(entries)==6 and len(set(x['samples'] for x in entries))==1
        for u in entries:
            log=(R/'segments'/u['tag']/mode/'encoder.log').read_text()
            assert ('WaveFrontSynchro:1 WaveFrontSubstreams:2'in log)if mode=='wpp'else ('Tiles: 2x1'in log)
    print('native/zip/off metadata verified')
def clocks(benchmarks):
    traffic={x['case']:x for x in rows(top/'primary_points.csv')if x['name']=='Current'}
    atlas={(x['case'],x['name']):x['sha256']for x in rows(top/'primary_points.csv')}
    for x in rows(M1/'Core/primary_points.csv'):
        if x['name']=='E2':atlas[x['case'],'E101']=x['sha256']
    for v in rows(M2/'Core/primary_points.csv'):
        if v['name']=='W1':atlas[v['case'],'W1']=v['sha256']
    sheets=[];keypoints=[];report=[]
    for bench in benchmarks:
        cases=defaultdict(dict);tags=[];anchor=R/'timing'/bench
        details=rows(anchor/'clock.csv')
        assert len(details)=={'matched':560,'stress':120,'pilot':32,'budget':64,'equivalent':224}[bench]
        by=defaultdict(list)
        for x in details:
            tag=x['method'];k=x['case'];i=int(x['cycle'])
            if tag not in tags:tags.append(tag)
            ext=traffic[k]
            assert tag not in cases[k,i]
            assert x['core']=='4'and x['md5']==x['frames']=='32'
            route='Current' if tag.endswith('_0')else 'D1' if tag=='F1'else tag
            assert atlas[k,route]==x['input'],(k,route)
            cases[k,i][tag]=float(x['cpu']);by[k,i].append(x)
            sheets.append(dict(benchmark=bench,**x))
        pts=sorted(set(k for k,i in cases))
        for k in pts:
            for i in range(2):
                assert set(cases[k,i])==set(tags)
                assert {x['boot'] for x in by[k,i]}.__len__()==1
            assert [x['method']for x in by[k,0]]==[x['method']for x in by[k,1]][::-1]
        tags=['Current']+sorted(set(tags)-{'Current'})
        for tag in tags:
            vals=[]
            for k in pts:
                raw=[cases[k,i][tag]for i in range(2)];ref=[cases[k,i]['Current']for i in range(2)]
                vals.append(dict(benchmark=bench,version=tag,case=k,title=traffic[k]['title'],qp=traffic[k]['qp'],category=traffic[k]['category'],
                    t0=raw[0],t1=raw[1],c0=ref[0],c1=ref[1],active=sum(raw),current=sum(ref),ratio=100*sum(raw)/sum(ref),
                    round0=100*raw[0]/ref[0],round1=100*raw[1]/ref[1]))
            keypoints+=vals
            groups=['overall']+sorted(set(t[k]for t in vals for k in ('title','category','qp')))
            for label in groups:
                subset=[t for t in vals if label=='overall'or label in (t['title'],t['category'],t['qp'])]
                def ratio(h):
                    return 100*sum(t['active']for t in h)/sum(t['current']for t in h)
                t0=sum(t['active']for t in subset);c0=sum(t['current']for t in subset)
                loo=[ratio([t for t in subset if t['title']!=title])for title in set(t['title']for t in subset)if any(t['title']!=title for t in subset)]
                v=[t['ratio']for t in subset];s=[t for t in details if t['method']==tag and t['case']in {a['case']for a in subset}]
                report.append(dict(benchmark=bench,version=tag,group=label,count=len(v),active=t0,reference=c0,ratio=ratio(subset),unweighted=stat.mean(v),median=stat.median(v),
                   round0=100*sum(t['t0']for t in subset)/sum(t['c0']for t in subset),round1=100*sum(t['t1']for t in subset)/sum(t['c1']for t in subset),
                   minpoint=min(v),maxpoint=max(v),worst=max(subset,key=lambda t:t['ratio'])['case'],over107=sum(a>107 for a in v),over105=sum(a>105 for a in v),
                   leave_min=min(loo)if loo else '',leave_max=max(loo)if loo else '',max_rss=max(int(q['rss'])for q in s)))
    dump(fin/'clock.csv',sheets);dump(fin/'per_point.csv',keypoints);dump(fin/'time.csv',report)
    print('all ordered strata verified',len(sheets),len(report))
def final():
    startup()
    serial=rows(R/'serial/check.csv');assert len(serial)==22
    add(fin,'serial.csv',R/'serial/check.csv');add(fin,'reencode.json',R/'fromzip/reencode.json')
    base=next(x for x in serial if x['candidate']=='Current');a=[]
    for t in ['Current','W1','C1','D1','D2','D3','D4','E1','E2','off','C1_zero']:
        s=[x for x in serial if x['candidate']==t];assert len(s)==2
        assert int(s[0]['order'])+int(s[1]['order'])==10
        assert all(x['samples']==base['samples']and x['stream']==s[0]['stream']for x in s)
        if s[0]['mode']=='0':assert s[0]['stream']==base['stream']
        cpu=sum(float(x['cpu'])for x in s)
        a.append(dict(version=t,sec=cpu,ratio=100*cpu/a[0]['sec']if a else 100.,maxrss=max(int(x['enc_rss'])for x in s),bits=s[0]['bits'],t0=s[0]['cpu'],t1=s[1]['cpu']))
    dump(fin/'enc.csv',a)
    for z in ['tariffs.csv','certificate.csv']:add(fin,z,R/'maths'/z)
    for f in ['comparison.json','decoded.csv','version.json']:add(fin,'F1_'+f,R/'F1'/f)
    add(fin,'F1_identity.json',R/'versions/F1/identity.json')
    clocks(['pilot','budget','matched','stress','equivalent'])
    seal(fin,dict(baseline=sha(R/'identity.json'),registry=sha(top/'registry.csv')));sync()
if __name__=='__main__':
    if len(sys.argv)>1:startup()
    else:final()



