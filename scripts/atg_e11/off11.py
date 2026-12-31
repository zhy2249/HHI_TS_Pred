from native11 import *
def wait():
    while not (R/'timing/main/totals.csv').exists():time.sleep(5)
    for i in range(360):
        if (R/'T1/decoded.csv').is_file():break
        time.sleep(1)
    assert (R/'T1/decoded.csv').is_file()
    z=R/'versions/T1/HHI'
    assert sha(z/'E11-SHA256SUMS')==json.loads((z.parent/'identity.json').read_text())['pack']
    f=R/'off/HHI';base=f.parent
    if not f.exists():shutil.copytree(z,f)
    for p in z.rglob('*'):
        if not p.is_file():continue
        q=f/p.relative_to(z)
        if p.name=='TypeDef.h' and q.exists() and q.read_text()==p.read_text().replace('#define JVET_BJUT_ATG_E11 1\n','#define JVET_BJUT_ATG_E11 0\n'):continue
        if not q.is_file()or sha(q)!=sha(p):
            q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    sync()
    c=P('source/Lib/CommonLib/TypeDef.h')
    s=(z/c).read_text()
    new=s.replace('#define JVET_BJUT_ATG_E11 1\n','#define JVET_BJUT_ATG_E11 0\n')
    assert s!=new and (f/c).read_text() in (new,s)
    if (f/c).read_text()==s:write(f/c,new)
    subprocess.run(['nice','-n','15','taskset','-c','7,9,11','make','-j'],cwd=f,env=dict(clean(),HHI_JOBS='3'),check=True)
    apps=f/'bin/release';p=checkapp('T1','EncoderApp');proof=[]
    for name in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:assert (apps/name).stat().st_size>1000000
    for bits,env,ret in [(p,{},0),(p,{'HHI_ATG_E11_POLICY':'0'},0),(p,{'HHI_ATG_E11_POLICY':'1'},0),(p,{'HHI_ATG_E11_POLICY':'2'},2),(p,{'HHI_ATG_E10':'4'},2),(apps/'EncoderApp',{'HHI_ATG_E11_POLICY':'1'},2),(apps/'EncoderApp',{},0)]:
        a=subprocess.run([bits,'--help'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=base,env=dict(clean(),**env))
        text=a.stdout.decode(errors='ignore')
        assert ('Unsupported or conflicting' in text)==bool(ret) and (not ret or a.returncode==ret)
        assert 'revision=T1 'in text
        proof.append(dict(binary=sha(bits),options=env,rc=a.returncode))
    for k in ['lowdelay_RaceHorsesC_s224_f3_q37','LB_FourPeople_s96_f32_q22']:
        sc,k,n,p0=at(k)
        decode('off',apps/'DecoderApp',-1,p0/'input.bin',base/k,k,n,p0,baseline()[k])
    k='lowdelay_RaceHorsesC_s224_f3_q37'
    for tag,exe,path in [('off',apps/'DecoderApp',R/'Tree/streams/level80'/k/'stream.bin'),('identity',checkapp('T1'),R/'Orbit/streams/rich'/k/'stream.bin')]:
        a=subprocess.run([exe,'-b',path],cwd=base,env=clean(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        s=a.stdout.decode(errors='replace')
        assert a.returncode and ('unknown E11'in s or 'requires E11'in s),s[-300:]
        write(base/(tag+'.log'),s)
    # A tiny synthetic frame pair, independently encoded with both off paths and the frozen anchor.
    raw=R4/'segments/probe.yuv';products=[]
    for key,binary,env in [('macrooff',apps/'EncoderApp',{}),('runtimeoff',p,{'HHI_ATG_E11_POLICY':'0'}),('reference',REF/'EncoderApp',{})]:
        bit=base/(key+'.bin');dst=base/(key+'.yuv')
        args=[binary,'-c',W/'cfg/encoder_lowdelay_nx2High.cfg','-c',W/'cfg/per-sequence/RaceHorsesC.cfg','-i',raw,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',bit,'-o',dst]
        response,_,_=exec_checked(args,base,key+'.log',dict(clean(),**env))
        assert key=='reference'or 'revision=T1 policy=0'in response
        products.append((sha(bit),sha(dst)))
        assert products[-1]==products[0]
    write(base/'proof.json',json.dumps(dict(inputs=sha(z/'E11-SHA256SUMS'),control=sha(f/c),modes=proof,reject_wrong=2,synthetic=products,apps={n:sha(apps/n)for n in ['EncoderApp','DecoderApp','DecoderAnalyserApp']}),indent=2))
    print('off verification OK');sync()
if __name__=='__main__':wait()

