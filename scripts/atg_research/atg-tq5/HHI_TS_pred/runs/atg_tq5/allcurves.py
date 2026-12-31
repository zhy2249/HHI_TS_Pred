from feedback4 import *
ledger=codec.ledger
def direct(signal,tests,prefix):
 out=[];curves=[];qpresults=[];sums=[]
 for ref,trial in tests:
    pair=dict(model=trial,ref=ref)
    for title in ['RaceHorsesC','FourPeople']:
        rows=[]
        for k in cases():
            if title not in k:continue
            get=lambda m:next(q for q in signal if q['key']==k and q['method']==m)
            a,b=get(ref),get(trial)
            row=dict(**pair,sequence=title,key=k,qp=a['qp'],status='measured',anchor_record_status='pass',test_record_status='pass',anchor_rate_kbps=a['rate_kbps'],test_rate_kbps=b['rate_kbps'],anchor_bits=a['bits'],test_bits=b['bits'],anchor_sha=a['stream'],test_sha=b['stream'])
            for c in 'YUV':row['anchor_psnr_'+c.lower()+'_db']=a[c];row['test_psnr_'+c.lower()+'_db']=b[c]
            rows.append(row)
        z=ledger.sequence_result(rows);assert z['status']=='complete',z
        curves.append(dict(**pair,sequence=title,**z));out.extend(rows)
        for q in old.qps:
            m=ledger.qp_result(rows,q);assert m['status']=='calculated',m
            qpresults.append(dict(**pair,sequence=title,**m))
    avg=dict(**pair,**{k:st.mean(row[k]for row in curves[-2:])for k in ledger.BD})
    sums.append(avg)
    print(prefix,trial,ref,*['%.6f'%x['bd_611_pct']for x in curves[-2:]+[avg]])
 for name,rs in [('curves',curves),('points',out),('qps',qpresults),('results',sums)]:write(V/(prefix+'_'+name+'.csv'),rs)
def app(k,name):
 return {'Current':info(k)['stream'],'J3-Add':wdir(k,3)/'stream.bin','J3-Add+F1':V/f'local/{k}/31/stream.bin','J3-Add+F3':V/f'loop/{k}/loop.bin'}[name]
def summarize():
 import loop
 loop.case=info
 ledger.self_test()
 rows=[];allframes=[]
 for k in cases():
    m=info(k);d=V/f'loop/{k}';r=load(d/'record.json')
    assert r['qp']==m['qp']and r['firstMatch']and r['md5']==3 and r['encoded']==sha(root(3,3)/'bin/release/EncoderApp')
    assert r['recon']==sha(d/'enc.yuv')==sha(d/'dec.yuv')
    assert r['stream']==sha(d/'loop.bin')and r['F3']==old.count((d/'loop.bin').read_bytes())
    base=wdir(k,0)/'rec.yuv';check=V/f'local/{k}/31'
    assert (check/'rec.yuv').read_bytes()[:m['width']*m['height']*3]==(d/'dec.yuv').read_bytes()[:m['width']*m['height']*3]
    assert retag((check/'stream.bin').read_bytes(),3,1,True)==(wdir(k,3)/'stream.bin').read_bytes()
    for name,signal,log in [('Current',base,m['log']),('J3-Add',base,m['log']),('J3-Add+F1',check/'rec.yuv',None),('J3-Add+F3',d/'dec.yuv',d/'enc.log')]:
        file=app(k,name);bits=old.count(file.read_bytes());vec=metrics(k,signal);yuv=vec.mean(0)
        if log:
            text=log.read_text()
            a=re.findall(r'^\s*3\s+a\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)',text,re.M)
            assert len(a)==1 and np.max(abs(yuv-np.array(list(map(float,a[0][1:])))))<0.00006,(k,name,a,yuv)
        rows.append(dict(key=k,sequence=m['title'],qp=m['qp'],start=m['offset'],frames=3,method=name,bits=bits,rate_kbps=bits*m['fps']/3000,Y=yuv[0],U=yuv[1],V=yuv[2],stream=sha(file),output=sha(signal),VCL='native'if name in ('Current','J3-Add+F3')else'replay',anchor=sha(m['stream'])))
    allframes.extend(csvread(d/'frames.csv'))
 write(V/'short_signals.csv',rows);write(V/'closed_frames.csv',allframes)
 direct(rows,[('Current','J3-Add'),('J3-Add','J3-Add+F1'),('J3-Add','J3-Add+F3'),('J3-Add+F1','J3-Add+F3'),('Current','J3-Add+F3')],'short')
if __name__=='__main__':summarize()
