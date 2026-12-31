"""Recompute all direct B8 comparisons from the shipped short streams. Optional decoder check uses the local S10 build."""
from pathlib import Path
import argparse,csv,sys,hashlib,statistics as st,math,tempfile,json,re,subprocess,os,concurrent.futures as futures
here=Path(__file__).resolve().parent
HHI=here/'HHI'
sys.path[:0]=[str(HHI/'scripts/atg_e85'),str(HHI/'scripts/atg_e81'),str(HHI/'scripts')]
from rates import rows,curve,BD,self_test
from streams import prefix,count
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def near(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-8),(a,b)
d=here/'evidence/B8'
def stream(row):
    return here/'streams'/row['case']/(row['name']+'.bin')
def readback():
    if not __debug__:raise ValueError('Do not disable checking')
    self_test()
    cat=rows(d/'ritual_catalog.csv')
    ref={v['case']:v for v in cat}
    assert len(ref)==4 and {int(x['qp'])for x in cat}=={22,27,32,37}
    data=rows(d/'ritual_points.csv')
    a={(v['title'],v['name'],int(v['qp'])):v for v in data}
    assert len(data)==80 and len(a)==80 and len({x['name']for x in data})==20
    for x in data:
        assert x['category']=='B'and x['title']=='RitualDance'and int(x['start'])==256 and x['frames']=='8'
        raw=stream(x);data0=raw.read_bytes()
        assert sha(raw)==x['sha256']and len(data0)*8==int(x['file_bits'])
        b=count(data0);assert b==int(x['bits'])
        near(x['rate_kbps'],b*60/8000.)
        truth=a[x['title'],'Current',int(x['qp'])]
        assert x['current_bits']==truth['bits'] and truth['sha256']==ref[x['case']]['stream']
        for ch in 'yuv':near(truth['psnr_'+ch+'_db'],x['psnr_'+ch+'_db'])
    y=rows(d/'ritual_curves.csv');z=rows(d/'ritual_qp.csv')
    assert len(y)==114 and len(z)==456
    for v in y+z:
        result=curve(a,v['title'],v['reference'],v['method'],int(v['replaced'])if 'replaced'in v else None)
        for col in BD:near(result[col],v[col])
    for x in rows(d/'ritual_means.csv'):
        v,=[k for k in y if x['method']==k['method'] and x['reference']==k['reference']]
        for col in BD:near(x[col],v[col])
    for x in rows(d/'ritual_pieces.csv'):
        b=stream(a['RitualDance',x['name'],int(x['qp'])]).read_bytes()
        assert count(prefix(b,1))==int(x['idr_bits']) and count(b)==int(x['total'])==int(x['idr_bits'])+int(x['inter_bits'])
    proof=rows(d/'ritual_decoded.csv');assert len(proof)==76
    for v in proof:
        k=v['case'];x=a['RitualDance',v['method'],int(ref[k]['qp'])]
        assert v['input']==x['sha256'] and v['output']==v['cur_sha']==ref[k]['raw_sha'] and int(v['checked'])==8
    print('B8: 80 streams, 114 direct comparisons, 456 substitutions, 76 independent comparison receipts',flush=True)
    import struct
    prefix_data=rows(d/'prefix_points.csv')
    frames=rows(d/'prefix_original.csv')
    assert len(prefix_data)==640 and len(frames)==32
    tables={j:{} for j in range(1,9)}
    for v in prefix_data:
        n,q=int(v['frames']),int(v['qp'])
        key=(v['title'],v['name'],q)
        source=a[key];raw=stream(source).read_bytes()
        u=prefix(raw,n)
        assert hashlib.sha256(u).hexdigest()==v['input'] and v['source']==source['sha256']
        assert count(u)==int(v['bits'])
        near(count(u)*60./(1000*n),v['rate_kbps'])
        part=[z for z in frames if int(z['qp'])==q and int(z['position'])<n]
        assert len(part)==n
        for ch in 'YUV':
            ps=st.mean(struct.unpack('>d',bytes.fromhex(z['x'+ch].zfill(16)))[0] for z in part)
            near(ps,v['psnr_'+ch.lower()+'_db'])
        tables[n][key]=v
    early=rows(d/'prefix_curves.csv')
    assert len(early)==152
    for v in early:
        result=curve(tables[int(v['frames'])],v['title'],v['reference'],v['method'])
        for col in BD:near(result[col],v[col])
    for v in rows(d/'prefix_qp.csv'):
        result=curve(tables[int(v['frames'])],v['title'],v['reference'],v['method'],int(v['replaced']))
        for col in BD:near(result[col],v[col])
    print('Verified 640 prefix points, 152 prefix curves and their QP substitutions',flush=True)
    return data,ref
def native(args,data,reference):
    exe=Path(args.decoder).resolve()
    program=sha(exe)
    dest=Path(args.output).resolve()/program;dest.mkdir(exist_ok=True,parents=True)
    env={k:v for k,v in os.environ.items()if not k.startswith(('LD_PRELOAD','TS_','HHI_','E8_','GEOM_'))}
    def one(x):
        f=stream(x)
        ref=reference[x['case']]
        v=dict(case=x['case'],method=x['name'],program=program,stream=x['sha256'],samples=ref['raw_sha'],frames=8)
        folder=dest/x['case'];folder.mkdir(exist_ok=True)
        status=folder/(x['name']+'.json')
        if status.is_file()and status.stat().st_size:
            assert json.loads(status.read_text())==v
            return v
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            raw=Path(tmp)/'output.yuv'
            p=subprocess.run([exe,'-b',f,'-o',raw],capture_output=True,env=env,cwd=tmp)
            log=(p.stdout+p.stderr).decode(errors='replace')
            values=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',log)
            assert p.returncode==0 and ref['md5'].split('|')==values and len(values)==8,(x['name'],x['case'],log[-250:])
            assert raw.stat().st_size==8*1920*1080*3 and sha(raw)==v['samples']
            if x['name'].startswith('S'):assert 'ATG E9 SPS profile='+x['name'].split('-')[1]+'\n'in log
            if x['name']=='E85-M':assert 'ATG E8.5 SPS profile=5'in log
            if x['name']=='Current':assert 'ATG E8.1 SPS mode=0\n'in log
            status.write_text(json.dumps(v,indent=2))
            with status.open('rb')as fp:os.fsync(fp.fileno())
        return v
    with futures.ThreadPoolExecutor(args.jobs) as pool: results=list(pool.map(one,data))
    assert sha(exe)==program and len(results)==80
    with (dest/'native.csv').open('w')as fp:
        t=csv.DictWriter(fp,fieldnames=list(results[0]),lineterminator='\n')
        t.writeheader();t.writerows(results)
    print('Independent native verification',program,len(results),'streams',sum(v['frames']for v in results),'frames',flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--decoder',type=Path)
    cli.add_argument('--output',type=Path,default=here/'local_check')
    cli.add_argument('--jobs',type=int,choices=range(1,5),default=1)
    args=cli.parse_args()
    a,b=readback()
    if args.decoder:native(args,a,b)
