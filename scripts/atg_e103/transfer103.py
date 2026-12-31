from native103 import *
import runpy
from observe103 import collect
import tempfile
tags=['classB','freshB']
V=R/'transferB'
items=list(sources(tags))
def main():
    assert len(items)==12
    names=['C1','D1','D2','D3','D4']
    for _ in range(480):
        if all((R/m/'decoded.csv').is_file()for m in names):break
        time.sleep(1)
    info={t:json.loads((R/t/'version.json').read_text())for t in names}
    tests=[]
    for t,meta in info.items():
        assert len(rows(R/t/'decoded.csv'))==48
        k=meta['model']
        row=next(x for x in rows(R/meta['phase']/'ce/means.csv') if x['category']=='CE' and x['method']==k)
        assert int(row['wins'])==7 and float(row['bd_611_pct'])<-1
        tests.append((t,1,k,meta['sps']))
    seen={z['case']:z for z in rows(OLD/'docs/experiments/results/atg_e9_20261217/part11/s17_points.csv')if z['name']=='Current'}
    checks={k:sha(p/'input.bin')for _,k,_,p in items}
    assert all(checks[k]==seen[k]['sha256']for k in checks)
    freeze=dict(cases=checks,tests=tests,weights={t:sha(R/v['phase']/'plan.json')for t,v in info.items()})
    if (V/'seal.json').exists():assert json.loads((V/'seal.json').read_text())==json.loads(json.dumps(freeze))
    write(V/'seal.json',json.dumps(freeze,indent=1));sync()
    with futures.ThreadPoolExecutor(2)as pool:list(pool.map(collect,items))
    # Separate manifest, no update to fitted C/E sample lists.
    write(V/'files.txt',''.join(f'{sc} {k} {n} {p}\n'for sc,k,n,p in items))
    if not (V/'trace').exists():(V/'trace').symlink_to(R/'trace',target_is_directory=True)
    for tag,j,m,code in tests:
        data=R/info[tag]['phase']/m;reg=V/m
        tool='strict_replay' if tag=='C1' else 'price_replay'
        assert all((data/f'{g}.code').is_file()for g in range(20))
        reg.mkdir(exist_ok=True)
        if not (reg/m).exists():(reg/m).symlink_to(data,target_is_directory=True)
        write(reg/'order.txt',m+' 4\n')
        subprocess.run([R/tool,V,','.join(tags),m],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    records=[];curves=[];points=[]
    for sc,k,n,p in items:
        ref=seen[k];s=(p/'input.bin').read_bytes();assert count(s)==int(ref['bits'])
        base=dict(scope=ref['scope'],case=k,title=ref['title'],category='B',qp=ref['qp'],start=ref['start'],frames=n,name='Current',bits=count(s),file_bits=len(s)*8,current_bits=count(s),sha256=sha(p/'input.bin'),rate_kbps=ref['rate_kbps'],current_rate_kbps=ref['rate_kbps'],**{k1:ref[k1]for k1 in ['psnr_y_db','psnr_u_db','psnr_v_db','current_psnr_y_db','current_psnr_u_db','current_psnr_v_db']},status='native_current')
        points.append(base)
        for tag,j,m,code in tests:
            v=V/m/'streams'/m/k
            bare,_=rewrite(s,p,v,n);blob=signal(bare,code);h=v/'stream.bin';h.write_bytes(blob)
            points.append(dict(base,name=m,bits=count(blob),file_bits=len(blob)*8,sha256=sha(h),rate_kbps=count(blob)/count(s)*float(ref['rate_kbps']),status='integer_replay'))
    for label in ('B3','B8'):
        index={(x['title'],x['name'],int(x['qp'])):x for x in points if x['scope']==label}
        for tag,j,m,code in tests:
            for title in sorted(set(x[0]for x in index)):
                v=curve(index,title,'Current',m);curves.append(v);print(v['title'],m,v['bd_611_pct'],flush=True)
    dump(V/'points.csv',points);dump(V/'curves.csv',curves);sync()
    for wait in range(500):
        if all((R/tag/'decoded.csv').exists()for tag,_,_,_ in tests):break
        time.sleep(3)
    ref=baseline()
    def run(x):
        (sc,k,n,p),(tag,j,m,code)=x
        stream=V/m/'streams'/m/k/'stream.bin'
        dest=V/'decoded'/k/m
        u=decode(tag,checkapp(tag),j,stream,dest,k,n,p,ref[k])
        return dict(tag=tag,method=m,**u)
    with futures.ThreadPoolExecutor(2)as pool:records=list(pool.map(run,[(x,t)for x in items for t in tests]))
    assert len(records)==len(tests)*len(items)
    for y in points:
        if y['name']!='Current':
            e=next(t for t in records if y['case']==t['case']and y['name']==t['method'])
            assert e['input']==y['sha256'] and y['frames']==e['md5']
            y['status']='replay_decoded'
    dump(V/'decoded.csv',records);dump(V/'points.csv',points);print('B checked',len(records),sum(x['md5']for x in records));sync()
if __name__=='__main__':main()



