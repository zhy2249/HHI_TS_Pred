"""A/B implementation of unchanged S13 thresholds. Identical linker ordering within the pair."""
from products13 import *
import shutil,time,fcntl
from scale3 import compile_it
from combine import inventory
import check_native
lab=r/'products13'
srcB='source/Lib/DecoderLib/BinDecoder.cpp'
def check():
    refactor()
    s=(t/'check13.cpp').read_text()
    i=s.index('struct TestFrame:');j=s.index('static vector<Term> restrict13',i)
    kernel=(lab/'Atg9Spectrum.h').read_text().replace('#pragma once','').replace('namespace Atg9','namespace Cross13')
    s=s[:i]+kernel+'\n'+s[j:]
    s=s.replace('TestFrame p{}','AtgPath::State p{}').replace('Atg9::spectrum(p','Cross13::spectrum(p').replace('root+"/check13.csv"','root+"/products13/checked.csv"')
    assert 'TestFrame'not in s and 'Cross13::spectrum'in s
    (t/'compare13fast.cpp').write_text(s)
    compile_it('compare13fast')
    subprocess.run([r/'compare13fast',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    assert sha(lab/'checked.csv')==sha(r/'check13.csv')
    print('same per-event rows and number of events',flush=True)
def build(label):
    bd=w/'build/vscode-r'
    entries=json.loads((bd/'compile_commands.json').read_text())
    a,=[v for v in entries if v['file'].endswith('/BinDecoder.cpp')and '/DecoderLib.dir/'in v['command']]
    out=lab/label;(out/'CommonLib').mkdir(exist_ok=True,parents=True)
    obj=out/'BinDecoder.o';args=shlex.split(a['command'])
    shutil.copyfile(base/srcB,out/'BinDecoder.cpp')
    shutil.copyfile(base/lib/'Atg85.h',out/'CommonLib/Atg85.h')
    shutil.copyfile(lab/'Atg9Spectrum.h' if label=='product'else base/path,out/'CommonLib/Atg9Spectrum.h')
    deps=out/'deps.d'
    command=args[:args.index('-o')]+['-I'+str((w/srcB).parent),'-I'+str(w/lib),'-MD','-MF',deps,'-c',out/'BinDecoder.cpp','-o',obj]
    subprocess.run(command,cwd=bd,check=True)
    assert str(out/'CommonLib/Atg9Spectrum.h')in deps.read_text(),deps.read_text()[:180]
    cwd=bd/'source/App/DecoderApp'
    link=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(out/'DecoderApp')
    link[link.index('-o'):link.index('-o')]=[str(obj)]
    subprocess.run(link,cwd=cwd,check=True)
    meta=dict(source=sha(out/'CommonLib/Atg9Spectrum.h'),bin=sha(out/'DecoderApp'),base=sha(base/'E9-SHA256SUMS'))
    (out/'identity.json').write_text(json.dumps(meta,indent=2))
    print(label,meta,flush=True)
    subprocess.run(['sync','-f',r],check=True)
def validate():
    inputs={key:(n,p) for tag,key,n,p in inventory()}
    raw=rows(r/'results13/checks.csv')
    option=[]
    for code in ['product','ref']:
        for v in raw:
            if v['algorithm'] not in ['s13_high','s13_lite']:continue
            if code=='ref' and v['case'] not in ['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37']:continue
            if code=='product' and v['algorithm']=='s13_lite' and '_f32_'in v['case'] and not v['case'].endswith('q22'):continue
            option.append((code,v))
    def run(task):
        code,x=task;k=x['case'];n,p=inputs[k]
        dest=lab/code/x['algorithm']/k;rec=dest/'ok.json'
        exe=lab/code/'DecoderApp';stream=r/x['algorithm']/k/'stream.bin'
        if not rec.exists()or rec.stat().st_size==0:
            z=check_native.decode(exe,stream,dest,k,n,p,int(x['profile']))
            assert x['cur_sha']==z['output'] and z['input']==x['input']
            (dest/'rec.yuv').unlink()
            rec.write_text(json.dumps(z))
            with rec.open('rb')as f:os.fsync(f.fileno())
        z=json.loads(rec.read_text())
        assert z['checked']==n and sha(exe)==z['decoder']and x['cur_sha']==z['output'] and x['input']==z['input']==sha(stream)
        return dict(layout=code,**z)
    with futures.ThreadPoolExecutor(3) as pool:proofs=list(pool.map(run,option))
    save(lab/'proofs.csv',proofs)
    print('native validation',len(proofs),sum(x['checked']for x in proofs),flush=True)
    subprocess.run(['sync','-f',lab],check=True)
if __name__=='__main__':
    for line in (base/'E9-SHA256SUMS').read_text().splitlines():
        h,loc=line.split('  ',1);assert sha(w/loc)==h
    check()
    for label in ['product','ref']:build(label)
    validate()
