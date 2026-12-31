"""Direct 4-QP comparisons, never add BD-rates from different comparisons."""
from pathlib import Path
import sys,json,itertools,statistics as st,csv
from remux import sha,count,dump
from ledger import summary,sequence_result,BD,self_test
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def table(base,folder):
    return {(v['case'],int(v['mode'])):v for v in rows(base/folder/'streams.csv')}
def curve(p,seq,ref,mode,qp=None):
    series=[]
    for q in (22,27,32,37):
        z=dict(qp=q,anchor_record_status='pass',status='measured')
        for k,j in [('anchor',ref),('test',mode if qp in (None,q) else ref)]:
            v=p[seq,j,q]
            for t in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):z[k+'_'+t]=float(v[t])
        series.append(z)
    a=sequence_result(series)
    assert a['status']=='complete',a
    v=p[seq,mode,22]
    return dict(scope=v['scope'],title=seq,start=v['start'],frames=v['frames'],reference=p[seq,ref,22]['name'],method=v['name'],**{k:a[k] for k in BD},gap=a['max_vba_gap_pp'])
def report(root,tag,out,scope,meta=False):
    baseline=table(root,'ref-'+scope);new=table(root,tag+'-'+scope)
    p={};seqs=[];methods={0:'Current',1:'E4.1',3:'E8.2',5:'E8.3-F'}
    for x in new.values():methods[int(x['mode'])]=x['model']
    assert min(new.keys(),key=lambda x:x[1])[1]>=7
    for _,name,n in (line.split()for line in (root/(scope+'.txt')).read_text().splitlines()):
        _,title,s,f,q=name.split('_')
        qp=int(q[1:]);n=int(n)
        if title not in seqs:seqs.append(title)
        fps={'FourPeople':60,'Johnny':60,'BasketballDrill':50,'RaceHorsesC':30}[title]
        raw=root/'data'/name
        poc,yuv,seconds=summary(raw/'encode.log',n,(raw/'input.bin').read_bytes(),fps)
        assert [v[-1] for v in poc]==json.loads((raw/'ready.json').read_text())['md5']
        for m,meth in methods.items():
            v=(baseline if m<7 else new)[name,m]
            b=(root/v['stream']).read_bytes()
            bits=int(v['bits'])
            assert count(b)==bits and sha(b)==v['sha256']
            if m>=7:assert int(v['md5'])==n
            if meta:
                native=next((x for x in meta if x['case']==name and int(x['mode'])==m),None)
            else:native=None
            if native:
                assert native['sha256']==v['sha256'] and int(native['pictures'])==n
            stat='native' if native else ('stored-Current' if m==0 else 'path-rewrite')
            def bp(k):return int(baseline[name,k]['bits'])
            p[title,m,qp]=dict(scope=scope,case=name,title=title,start=int(s[1:]),frames=n,qp=qp,mode=m,name=meth,bits=bits,
                file_bits=len(b)*8,rate_kbps=bits*fps/n/1000,psnr_y_db=yuv[0],psnr_u_db=yuv[1],psnr_v_db=yuv[2],
                current_bits=bp(0),current_rate_kbps=bp(0)*fps/n/1000,current_psnr_y_db=yuv[0],current_psnr_u_db=yuv[1],current_psnr_v_db=yuv[2],
                pct_Current=100*(bits/bp(0)-1),pct_E82=100*(bits/bp(3)-1),pct_F=100*(bits/bp(5)-1),
                stream=v['stream'],sha256=v['sha256'],log='data/'+name+'/encode.log',source=stat)
    assert len(p)==8*len(methods)
    dump(out/(scope+'_points.csv'),list(p.values()))
    per=[];repl=[];means=[]
    for a,b in itertools.combinations(methods,2):
        lines=[curve(p,v,a,b) for v in seqs];per.extend(lines)
        if b>=7:
            for title in seqs:
                for q in (22,27,32,37):repl.append(dict(**curve(p,title,a,b,q),replaced=q))
        means.append(dict(scope=scope,reference=methods[a],method=methods[b],**{k:st.mean(z[k]for z in lines) for k in BD},points=8))
        if b>=7:print(scope,methods[b],methods[a],*(round(means[-1][k],5)for k in BD))
    dump(out/(scope+'_curves.csv'),per);dump(out/(scope+'_qp.csv'),repl);dump(out/(scope+'_means.csv'),means)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test()
    root,tag,dest,*scopes=sys.argv[1:]
    native=Path(dest)/'native.csv'
    for scope in scopes:report(Path(root),tag,Path(dest),scope,rows(native)if native.exists()else None)
