"""Read Current streams with the original arithmetic decoder. Reuse only the paired observation hooks from S17."""
from hub import *
import shlex
folder=R/'observe';app=folder/'Observer'
def build():
    folder.mkdir(exist_ok=True)
    bd=OLD/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    assert sha(S17/'HHI/E9-SHA256SUMS')=='e79e047be1e77a5ff2d1095ea6d04f31cb2d37703ea8c121822ad20494433b20'
    for file in ('BinDecoder.cpp','CABACReader.cpp'):
        d,=[z for z in db if z['file'].endswith('/'+file)and '/DecoderLib.dir/'in z['command']]
        name='source/Lib/DecoderLib/'+file
        f=OLD/name;assert sha(f)==sha(S17/'HHI'/name)
        s=f.read_text()
        if file=='CABACReader.cpp':
            s=s.replace('m_binDecoder.setPathMode(slice.m_sps->m_atgPathMode);','m_binDecoder.setPathMode(41);')
            assert 'setPathMode(41)'in s
        else:
            s='#include "capture.h"\n'+s
            start='template<class BinProbModel> unsigned TBinDecoder<BinProbModel>::decodeBin(unsigned ctxId)'
            base=subprocess.check_output(['git','show','e25ebd6:'+name],text=True,cwd=W)
            s=s[:s.index(start)]+base[base.index(start):]
            s=s.replace('  probModel.update(bin);','  E10Probe::bin(path,ctxId,probModel,bin);\n  probModel.update(bin);')
            s=s.replace('  path.start();','  path.start();\n  E10Probe::init();')
            s=s.replace('void BinDecoderBase::finish()\n{','void BinDecoderBase::finish()\n{\n  E10Probe::done();')
            for text in ('bin,1','value,numBins','bins,numBins'):
                key='if (tsAudit) { tsAudit->ep('+text+'); }'
                assert s.count(key)==1
                s=s.replace(key,key+'\n  E10Probe::ep('+text+');')
            assert s.count('E10Probe::bin(')==1 and s.count('E10Probe::done')==1 and 'Atg85::request('not in s
        dst=folder/file;dst.write_text(s)
        cmd=shlex.split(d['command']);out=dst.with_suffix('.o')
        cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(T),'-I'+str(W/'source/Lib/CommonLib/E10'),'-c',str(dst),'-o',str(out)]
        subprocess.run(cmd,check=True,cwd=bd);objs.append(str(out))
    cwd=bd/'source/App/DecoderApp'
    cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(app);cmd[cmd.index('-o'):cmd.index('-o')]=objs
    subprocess.run(cmd,check=True,cwd=cwd)
    print('Observer',sha(app),flush=True);sync()
def collect(task):
    sc,k,n,p=task
    dest=R/'trace'/k;dest.mkdir(exist_ok=True,parents=True)
    log=dest/'decode.log';ready=dest/'receipt.json'
    fields=[dest/(str(i)+ext)for i in range(n)for ext in ['.events','.nodes']]
    if ready.exists() and ready.stat().st_size:
        s=json.loads(ready.read_text())
        if s['observer']==sha(app) and s['input']==sha(p/'input.bin')and all(f.is_file()and s['files'][f.name]==sha(f) for f in fields):return s
    with log.open('wb')as out:subprocess.run([app,'-b',p/'input.bin'],stdout=out,stderr=out,check=True,cwd=dest,env=dict(clean(),E10_CAPTURE=str(dest)))
    m=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',log.read_text(errors='replace'))
    assert m==json.loads((p/'ready.json').read_text())['md5'] and len(m)==n
    assert len(list(dest.glob('*.events')))==n and all(f.stat().st_size>0 and f.stat().st_size%(58 if f.suffix=='.events'else 400)==0 for f in fields)
    s=dict(scope=sc,case=k,frames=n,input=sha(p/'input.bin'),observer=sha(app),log=sha(log),files={f.name:sha(f)for f in fields})
    write(ready,json.dumps(s));print('trace',k,n,flush=True)
    return s
def gather(tags):
    todo=list(sources(tags));collect(todo[0])
    with futures.ThreadPoolExecutor(3) as pool:a=list(pool.map(collect,todo))
    print('collected',len(a),sum(x['frames']for x in a),flush=True);sync()
if __name__=='__main__':
    if sys.argv[1]=='init':build();gather(FITTING+DEV)
    elif sys.argv[1]=='rest':gather(PRIMARY+CHECK)
    elif sys.argv[1]=='resume':gather(FITTING+DEV)

