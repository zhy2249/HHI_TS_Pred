from core104 import *
def startup():
    add(fin,'fromzip_ready.json',R/'fromzip/ready.json')
    add(fin,'resource_abi.csv',R/'resource/abi.csv')
    assert len(rows(R/'resource/abi.csv'))==13
    q={x['case']:x for x in rows(R/'independent/Current_points.csv')}
    for x in rows(R/'independent/L1_points.csv'):
        case=x['case'];name=x['name'];b=R/'independent'/name/case
        assert x['recon']==x['encoder_recon']==x['decoder_recon']==q[case]['recon']
        assert x['sha256']==sha(b/'stream.bin') and int(x['bits'])==count((b/'stream.bin').read_bytes())
        assert len(re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',(b/'decoder.log').read_text()))==3
    assert len(q)==8
    def readflags(base):
        return (base/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text().split('CXX_FLAGS = ')[1].strip()
    flags=readflags(W/'build/vscode-r')
    specs={'Current':MAIN/'build/retrained-cabac-20261211-verified/current','E2':W3/'build/vscode-r','W1':W2/'build/vscode-r','E104':W/'build/vscode-r','L1_zip':R/'fromzip/HHI/build/vscode-r','off':R/'off/HHI/build/vscode-r'}
    opts={k:readflags(dir)for k,dir in specs.items()if (dir/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').exists()}
    meta=dict(flags=opts,compiler=subprocess.check_output(['g++','-dumpfullversion'],text=True).strip(),processor=next(x for x in P('/proc/cpuinfo').read_text().splitlines()if x.startswith('model name')).split(':')[1].strip())
    write(fin/'compilation.json',json.dumps(meta,indent=1));print(meta)
    for tag in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:
        bb=json.loads((fin/'fromzip_ready.json').read_text())[tag]
        assert sha(R/'fromzip/HHI/bin/release'/tag)==bb['built'] and sha(checkapp('L1',tag))==bb['frozen']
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
    for x in rows(top/'compare_points.csv'):
        if x['name']in ('W1','E2'):atlas[x['case'],x['name']]=x['sha256']
    engines={v:sha(R/'versions'/v/'DecoderApp')for v in profiles}
    engines.update({'Current':sha_ref,'W1':sha(R2/'versions/W1/DecoderApp'),'E2':sha(R3/'versions/E2/DecoderApp')})
    sheets=[];keypoints=[];report=[]
    for bench in benchmarks:
        cases=defaultdict(dict);tags=[];anchor=R/'timing'/bench
        details=rows(anchor/'clock.csv')
        assert len(details)=={'main':560,'pressure':80,'pilot':64}[bench]
        by=defaultdict(list)
        for x in details:
            tag=x['method'];k=x['case'];i=int(x['cycle'])
            if tag not in tags:tags.append(tag)
            ext=traffic[k]
            assert tag not in cases[k,i]
            assert x['core']=='4'and x['md5']==x['frames']=='32'
            route='Current' if tag.endswith('_0')else 'D1' if tag=='F1'else tag
            assert x['decoder']==engines[tag.removesuffix('_0')] and float(x['cpu'])>0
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
    serial=rows(R/'serial/check.csv');assert len(serial)==30
    add(fin,'serial.csv',R/'serial/check.csv');add(fin,'reencode.json',R/'fromzip/reencode.json')
    base=next(x for x in serial if x['candidate']=='Current');a=[]
    for t in list(dict.fromkeys(x['candidate']for x in serial)):
        s=[x for x in serial if x['candidate']==t];assert len(s)==2
        assert int(s[0]['order'])+int(s[1]['order'])==14
        assert all((x['samples']==base['samples']or t in ['J1_half','J1_full'])and x['stream']==s[0]['stream']and x['samples']==s[0]['samples'] for x in s)
        if s[0]['mode']=='0':assert s[0]['stream']==base['stream']
        cpu=sum(float(x['cpu'])for x in s)
        a.append(dict(version=t,sec=cpu,ratio=100*cpu/a[0]['sec']if a else 100.,maxrss=max(int(x['enc_rss'])for x in s),bits=s[0]['bits'],same=int(s[0]['samples']==base['samples'])))
    dump(fin/'enc.csv',a)
    clocks(['pilot','main','pressure'])
    seal(fin,dict(baseline=sha(R/'identity.json'),registry=sha(top/'registry.csv')));sync()
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='initial':startup()
    else:
        wait(['timing/pressure/totals.csv','serial/check.csv','fromzip/ready.json'])
        if not(R/'fromzip/reencode.json').exists():subprocess.run([sys.executable,T/'reencode104.py'],check=True)
        final()

