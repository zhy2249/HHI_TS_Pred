from feedback104 import *
def verify(tag,pricing,scope):
    policy=tag+'R'+str(pricing)
    path=out/policy
    a=[];check=[];sh=[]
    for sc,k,n,p in sources([scope]):
        v=path/k/'verified.json'
        if not v.exists():continue
        f=json.loads(v.read_text())
        assert f['name']==policy and f['sha256']==sha(path/k/'stream.bin')and n==f['md5']==f['frames']
        assert sha(checkapp(tag,'EncoderApp'))==f['encoder'] and sha(checkapp(tag))==f['decoder']
        assert f['encoder_recon']==f['decoder_recon']==f['recon']==sha(path/k/'rec.yuv')
        m=json.loads((p/'ready.json').read_text())['md5']
        eq=[int(x==y) for x,y in zip(m,f['frame_md5'])]
        fixed=R/tag/'streams'/roster(tag)[1]/k/'stream.bin'
        match=int(sha(fixed)==f['sha256'])
        if pricing<=1:assert sum(eq)==3 and match
        c=count((path/k/'stream.bin').read_bytes());b=count(fixed.read_bytes())
        check.append(dict(case=k,policy=policy,frame0=eq[0],frame1=eq[1],frame2=eq[2],equal_bits=match,equal_samples=int(baseline()[k]==f['recon']),bits_fixed=b,bits_feedback=c,delta=c-b))
        if pricing==1:sh.extend(rows(path/k/'shadow.csv'))
        a.append(f)
    v=out/(policy+'-'+scope)
    dump(v.with_suffix('.check.csv'),check)
    if sh:dump(v.with_suffix('.shadow.csv'),sh)
    print(tag,pricing,len(a),'match',sum(x['equal_samples'] for x in check))
    if len(a)!=8:return
    meta=json.loads((R/tag/'version.json').read_text())
    fixed=R/meta['phase']/('dev'if scope=='main'else'extra')/'points.csv'
    table={};cols=['case','scope','title','start','frames','qp','name','bits','file_bits','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','sha256','status']
    for x in [r for r in rows(fixed)if int(r['frames'])==3 and r['name']in ('Current',meta['model'])]+a:
        y={i:x[i]for i in cols}
        if y['name']==meta['model']:y['name']=tag
        y['scope']=scope
        table[y['title'],y['name'],int(y['qp'])]=y
    assert len(table)==24
    dump(v.with_suffix('.points.csv'),list(table.values()))
    traces=[]
    for f,g in [('Current',tag),(tag,policy),('Current',policy)]:
        pair=[curve(table,t,f,g)for t in [places[0][0],places[1][0]]]
        assert max(x['gap']for x in pair)<1e-8
        traces+=pair
        print(f,g,*[round(x['bd_611_pct'],5)for x in pair],round(stat.mean(x['bd_611_pct']for x in pair),5))
    dump(v.with_suffix('.curves.csv'),traces)
if __name__=='__main__':verify(sys.argv[1],int(sys.argv[2]),sys.argv[3])
