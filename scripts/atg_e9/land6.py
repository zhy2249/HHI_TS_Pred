from foundation import *
import shlex
folder=r/'land6';probe=folder/'probe';app=probe/'LandApp'
def build():
    probe.mkdir(parents=True,exist_ok=True)
    bd=m.parents[1]/'build/vscode-r'
    db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    for name in ('CABACReader.cpp','BinDecoder.cpp'):
        obj,=[v for v in db if v['file'].endswith('/'+name)and '/DecoderLib.dir/'in v['command']]
        src=Path(obj['file']).read_text()
        def after(key,add):
            nonlocal src
            assert src.count(key)==1,key
            src=src.replace(key,key+'\n'+add)
        if name=='BinDecoder.cpp':
            after('void BinDecoderBase::start()\n{','  Land::events=0; ++Land::frame;')
            after('TBinDecoder<BinProbModel>::decodeBin(unsigned ctxId)\n{','  ++Land::events;')
            start='void BinDecoderBase::init('
        else:
            after('  bool canSpl[6] = { canNo, canQt, canBh, canBv, canTh, canTv };',
                  '  Land::enter(cs,partitioner,cuRestrictedLeft[to_underlying(partitioner.chType)],cuRestrictedAbove[to_underlying(partitioner.chType)]);')
            after('void CABACReader::cu_residual(CodingUnit &cu, Partitioner &partitioner, CUCtx &cuCtx)\n{','  Land::current(cu);')
            after('  coding_unit(cu, partitioner, cuCtx);','  Land::capture(cu);')
            start='void CABACReader::coding_tree('
        src=src.replace(start,'#include "land6.hpp"\n'+start)
        path=probe/name;path.write_text(src)
        args=shlex.split(obj['command']);objs.append(str(path.with_suffix('.o')))
        subprocess.run(args[:args.index('-o')]+['-I'+str(t),'-I'+str(Path(obj['file']).parent),'-c',str(path),'-o',objs[-1]],check=True,cwd=bd)
    cwd=bd/'source/App/DecoderApp'
    link=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    for i,v in enumerate(link):
        if v.endswith('.cpp.o'):link[i]=str(r/'sign_probe'/Path(v).name)
    link[link.index('-o')+1]=str(app)
    link[1:1]=objs
    subprocess.run(link,check=True,cwd=cwd)
    print('land reader',sha(app))
def run(task):
    sc,k,n,p=task;out=folder/k;out.mkdir(exist_ok=True)
    dst=out/'nodes.bin';log=out/'decode.log';rec=out/'status.json'
    if rec.exists()and rec.stat().st_size:
        data=json.loads(rec.read_text())
        if data['binary']==sha(app) and data['nodes']==sha(dst)and data['log']==sha(log)and data['source']==sha(p/'input.bin'):return
    with log.open('wb')as f:subprocess.run([app,'-b',p/'input.bin'],env=dict(clean(),E9_LAND=str(dst)),stdout=f,stderr=f,cwd=out,check=True)
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',log.read_text())
    assert len(md)==n and md==json.loads((p/'ready.json').read_text())['md5']
    import numpy as np
    pts=np.fromfile(dst,'<u4').reshape(-1,64)
    assert sorted(set(pts[:,0]))==list(range(1,n+1)),(k,np.unique(pts[:,0]))
    for j in range(n):
        z=pts[pts[:,0]==j+1];nn=(p/f'{j}.view').stat().st_size//88
        assert (z[:,1]<=nn).all() and (z[1:,1]>=z[:-1,1]).all()
        assert (z[:,2]==1).sum()>=1
    rec.write_text(json.dumps(dict(binary=sha(app),log=sha(log),nodes=sha(dst),source=sha(p/'input.bin'),num=len(pts),frames=n)))
    print(k,n,len(pts),flush=True)
if __name__=='__main__':
    import more
    inputs=list(cases())+list(more.paths())
    if sys.argv[1]=='build':build()
    else:
        jobs=[v for v in inputs if v[0]in sys.argv[1].split(',')]
        with futures.ThreadPoolExecutor(2)as workers:list(workers.map(run,jobs))
