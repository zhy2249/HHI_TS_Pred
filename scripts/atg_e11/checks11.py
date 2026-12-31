from deploy11 import *
import graph11,spectrum11
def audit(name,tags):
    old=R4/name/'bounded';main=M4/'Core'
    prev=rows(main/('cross_points.csv'if name=='cross'else 'ClassB_points.csv'))
    out=R/(name+"J")
    tags=tags.split(',')
    auth={tag:json.loads((R/tag/'version.json').read_text())for tag in tags}
    for tag in tags:
        meta=auth[tag]
        assert len(rows(R/tag/'decoded.csv'))==48
        avg=next(i for i in rows(R/meta['phase']/'ce/means.csv')if i['method']==meta['model']and i['category']=='CE')
        assert int(avg['wins'])==7 and float(avg['bd_611_pct'])<0
    z={x['case']:x for x in prev if x['name']=='Current'}
    spec={'old':sha(old/'files.txt'),'profiles':auth,'inputs':{k:x['sha256']for k,x in z.items()},'binaries':{k:sha(checkapp(k))for k in tags}}
    receipt=out/'freeze.json'
    if receipt.exists():assert json.loads(receipt.read_text())==spec
    else:write(receipt,json.dumps(spec,indent=2));sync()
    refs={x['case']:x['recon']for x in rows(R4/'independent/Current_points.csv')}if name=='cross'else baseline()
    jobs=[]
    for l in (old/'files.txt').read_text().splitlines():
        _,k,n,p=l.split();p=P(p)
        assert sha(p/'input.bin')==z[k]['sha256'] and int(n)==int(z[k]['frames'])
        jobs.append((name,k,int(n),p,old/'trace'/k))
    def task(v):
        graph11.collect(v)
        spectrum11.collect(v)
    with futures.ThreadPoolExecutor(2)as pool:list(pool.map(task,jobs))
    table=[x for x in prev if x['name']in ['Current','W1','M4','L1']]
    rec=[]
    for ph in sorted(set(v['phase']for v in auth.values())):
        plan=json.loads((R/ph/'plan.json').read_text())
        keep=[x for x in tags if auth[x]['phase']==ph]
        folder=out/ph
        for a,h in plan['hashes'].items():assert sha(R/ph/a)==h
        for a,h in plan['rules'].items():assert sha(R/ph/a/'rules')==h
        for nm,_,_ in plan['modes']:
            folder.mkdir(parents=True,exist_ok=True)
            if not (folder/nm).exists():(folder/nm).symlink_to(R/ph/nm,target_is_directory=True)
        write(folder/'order.txt',(R/ph/'order.txt').read_text())
        exe=R/{'Tree':'forest11','Orbit':'integral11','Refine':'precise11','Joint':'front11'}[ph]
        subprocess.run([exe,old,'new',name+'J/'+ph,R],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        for tag in keep:
            nm=auth[tag]['model']
            for sc,k,n,p,_ in jobs:
                path=folder/'streams'/nm/k
                src=p/'input.bin'
                assert sha(src)==z[k]['sha256']
                blob=signal(rewrite(src.read_bytes(),p,path,n)[0],auth[tag]['sps'])
                bit=path/'stream.bin';bit.write_bytes(blob)
                u=decode(tag,checkapp(tag),1,bit,out/'decoded'/tag/k,k,n,p,refs[k])
                rec.append(dict(tag=tag,**u))
                b=count(blob)
                table.append(dict(z[k],name=tag,sha256=sha(bit),bits=b,file_bits=len(blob)*8,rate_kbps=float(z[k]['rate_kbps'])*b/int(z[k]['bits']),status='replay_decoded'))
            print('checked',name,tag,flush=True)
    pts={(x['title'],x['name'],int(x['qp'])):x for x in table}
    scores=[curve(pts,t,base,s)for t in sorted({x['title']for x in table})for base in ('Current','W1','M4','L1')for s in tags]
    assert len(rec)==len(tags)*len(z) and max(k['gap']for k in scores)<1.e-8
    for s in scores:
        if s['reference']=='Current':print(name,s['title'],s['method'],s['bd_611_pct'])
    dump(out/'points.csv',table);dump(out/'curves.csv',scores);dump(out/'decoded.csv',rec);sync()
if __name__=='__main__':
    tags=sys.argv[1]
    for _ in range(1200):
        if all((R/tag/'decoded.csv').is_file()for tag in tags.split(',')):break
        time.sleep(3)
    for b in ('cross','transferB'):
        if not (R/(b+'J')/'decoded.csv').is_file():audit(b,tags)

