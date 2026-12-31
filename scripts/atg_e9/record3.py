from data3 import *
def registry():
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    cat=json.loads((outD/'part1/catalog.json').read_text())
    ident={k:cat[k]for k in ['S2','reference','reference_encoder','M','encoder_M','calculation','clock','input','new_shared']}
    ident.update(S3=app_info('S3'),frozen=sha(r/'freeze3.json'),versions={'s2_med':6,'s2_high':5,'s3_synth':8,'s3_rich':9},markers='0xe910 + profile',
                 active_inputs=1369,cohorts={'CE3':['main'],'B3':['classB'],'CE32':['history','dev32','unseen32']},
                 implementation={k:sha(t/k)for k in ['scale3.py','learn3.cpp','scale3.hpp','mix3.cpp','mix3.py','emit3.py','freeze.py','actual3.py','gates3.py','smoke3.py','time3.py','clocks.py','data3.py','stage3.py']})
    assert app_info('S2')==ident['S2']
    write(part/'catalog.json',json.dumps(ident,indent=2))
    write(part/'method.json',json.dumps(json.loads((r/'freeze3.json').read_text()),indent=2))
    for f in (r/'report3').glob('s3_*.csv'):cp(f,part/f.name)
    for f in ('gates3.csv','table3.csv'):cp(r/f,part/f)
    for f in ('points.csv','curves.csv','means.csv','qp.csv'):cp(r/'mix3_history'/f,part/'screen'/f)
    save(part/'market.csv',[x for x in rows(r/'bound3/points.csv')if x['scope']=='market'])
    evidence=[];smoke=[]
    for name in ['s3_synth','s3_rich']:
        receipt=rows(r/'bound3'/(name+'_verified.csv'))
        for x in receipt:evidence.append(dict(algorithm=name,**x))
        native=r/'smoke3'/key/name
        y=json.loads((native/'verified.json').read_text())
        assert y['exact']and y['input']==sha(native/'stream.bin')==sha(r/name/key/'stream.bin')
        assert y['output']==sha(native/'rec.yuv')==sha(native/'encoder.yuv')
        assert y['encoder']==ident['S3']['apps']['EncoderApp']
        assert y['decoder']==ident['S3']['apps']['DecoderApp']
        psnr=y.pop('psnr')
        del y['sec'],y['seconds']
        smoke.append(dict(algorithm=name,**y,psnr_y_db=psnr[0],psnr_u_db=psnr[1],psnr_v_db=psnr[2]))
    save(part/'native.csv',smoke)
    save(part/'reconstruction.csv',evidence)
    assert len(evidence)==90
    for name in ['pilot3','long3']:
        sub=r/'clocks'/name
        check_clock(sub)
        for x in rows(sub/'all.csv'):
            assert x['program']=={'S3-8':ident['S3']['apps']['DecoderApp'],'S3-9':ident['S3']['apps']['DecoderApp'],'S2-med':ident['S2']['apps']['DecoderApp'],'E85-M':ident['M'],'Current':ident['reference']}[x['method']]
            sel={'S3-8':'s3_synth','S3-9':'s3_rich','S2-med':'s2_med'}.get(x['method'],x['method'])
            v,=[a for a in rows(r/'bound3/bits.csv')if a['case']==x['case']and a['name']==sel]
            assert v['sha256']==x['stream']
        for f in ['all.csv','points.csv','means.csv','meta.json']:cp(sub/f,part/name/f)
    assert len(rows(part/'gates3.csv'))==84
    qa=r/'QA/S2';artifacts=[]
    for line in (qa/'proof.txt').read_text().splitlines():
        digest,path=line.split('  ')
        assert digest==sha(qa/'HHI'/path)
        artifacts.append(dict(file=Path(path).name,sha256=digest))
    assert len(set(x['sha256']for x in artifacts if x['file'].endswith('.yuv')))==1
    assert len(artifacts)==12
    for line in (r/'release/SHA256SUMS-S2').read_text().splitlines():
        h,n=line.split('  ');assert sha(r/'release'/n)==h;artifacts.append(dict(file=n,sha256=h))
    save(part/'build_S2.csv',artifacts)
    for k,v in [('S3-8','synth'),('S3-9','rich')]:
        print(k,sum(int(z['bytes'])*int(z[v])for z in rows(part/'table3.csv')))
    print('validated',recheck(part,'s3'))
if __name__=='__main__':registry()
