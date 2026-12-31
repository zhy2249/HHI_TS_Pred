from native104 import *
def wait():
    for i in range(360):
        if (R/'L1/decoded.csv').is_file():break
        time.sleep(1)
    assert (R/'L1/decoded.csv').is_file()
    z=R/'versions/L1/HHI'
    assert sha(z/'E104-SHA256SUMS')==json.loads((z.parent/'identity.json').read_text())['pack']
    f=R/'off/HHI';base=f.parent
    if not f.exists():shutil.copytree(z,f)
    for p in z.rglob('*'):
        if not p.is_file():continue
        q=f/p.relative_to(z)
        if p.name=='TypeDef.h' and q.exists() and q.read_text()==p.read_text().replace('#define JVET_BJUT_ATG_E104 1\n','#define JVET_BJUT_ATG_E104 0\n'):continue
        if not q.is_file()or sha(q)!=sha(p):
            q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    sync()
    c=P('source/Lib/CommonLib/TypeDef.h')
    s=(z/c).read_text()
    new=s.replace('#define JVET_BJUT_ATG_E104 1\n','#define JVET_BJUT_ATG_E104 0\n')
    assert s!=new and (f/c).read_text() in (new,s)
    if (f/c).read_text()==s:write(f/c,new)
    subprocess.run(['nice','-n','15','taskset','-c','7,9,11','make','-j'],cwd=f,env=dict(clean(),HHI_JOBS='3'),check=True)
    apps=f/'bin/release';p=checkapp('L1','EncoderApp');proof=[]
    for name in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:assert (apps/name).stat().st_size>1000000
    for bits,env,ret in [(p,{},0),(p,{'HHI_ATG_E104':'0'},0),(p,{'HHI_ATG_E104':'1'},0),(p,{'HHI_ATG_E104':'2'},2),(p,{'HHI_ATG_E10':'4'},2),(apps/'EncoderApp',{'HHI_ATG_E104':'1'},2),(apps/'EncoderApp',{},0)]:
        a=subprocess.run([bits,'--help'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=base,env=dict(clean(),**env))
        text=a.stdout.decode(errors='ignore')
        assert ('Unsupported or conflicting' in text)==bool(ret) and (not ret or a.returncode==ret)
        h=re.search(r'E10.4 encoder compiled=(\d+) revision=(\S+) profile=(-?\d+)',text)
        assert h and h[2]=='L1'and int(h[1])==int(bits==p)
        assert int(h[3])==(-1 if ret else int(env.get('HHI_ATG_E104',int(bits==p))))
        proof.append(dict(bin=sha(bits),compiled=h[1],env=env,selected=h[3],rc=a.returncode))
    for binary,env in [(p,{'HHI_ATG_E104_RDO':'7'}),(p,{'HHI_ATG_E104':'0','HHI_ATG_E104_RDO':'2'}),(apps/'EncoderApp',{'HHI_ATG_E104_RDO':'2'}),(p,{'HHI_ATG_E103':'1'})]:
        z0=subprocess.run([binary,'--help'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=base,env=dict(clean(),**env))
        assert z0.returncode==2 and b'Unsupported or conflicting' in z0.stdout
        proof.append(dict(bin=sha(binary),env=env,rc=z0.returncode))
    for k in ['lowdelay_RaceHorsesC_s224_f3_q37','LB_FourPeople_s96_f32_q22']:
        sc,k,n,p0=at(k)
        decode('off',apps/'DecoderApp',-1,p0/'input.bin',base/k,k,n,p0,baseline()[k])
    k='lowdelay_RaceHorsesC_s224_f3_q37'
    for tag,exe,path in [('off',apps/'DecoderApp',R/'Axis/streams/wide'/k/'stream.bin'),('identity',checkapp('L1'),R/'Taps/streams/deep'/k/'stream.bin')]:
        a=subprocess.run([exe,'-b',path],cwd=base,env=clean(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        s=a.stdout.decode(errors='replace')
        assert a.returncode and ('unknown E10.'in s or 'requires E10.'in s),s[-300:]
        write(base/(tag+'.log'),s)
    write(base/'proof.json',json.dumps(dict(inputs=sha(z/'E104-SHA256SUMS'),control=sha(f/c),modes=proof,reject_wrong=2,apps={n:sha(apps/n)for n in ['EncoderApp','DecoderApp','DecoderAnalyserApp']}),indent=2))
    print('off verification OK');sync()
if __name__=='__main__':wait()




