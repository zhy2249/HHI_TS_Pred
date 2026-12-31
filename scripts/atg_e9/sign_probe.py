"""Reference-only observation of real reconstruction-time sign costs and parser order."""
from foundation import *
import shlex
probe=r/'sign_probe';app=probe/'DecoderProbe'
def buildapp():
    probe.mkdir(exist_ok=True)
    target=m.parents[1];bd=target/'build/vscode-r'
    db=json.loads((bd/'compile_commands.json').read_text());obj=[]
    for name,lib in [('TrQuant.cpp','CommonLib'),('CABACReader.cpp','DecoderLib'),('DecSlice.cpp','DecoderLib')]:
        v,=[a for a in db if a['file'].endswith('/'+name) and f'/{lib}.dir/'in a['command']]
        path=Path(v['file']);src=path.read_text()
        if name=='TrQuant.cpp':
            key='    resiSign            = signsPredArea[signIdx++];'
            assert src.count(key)==1
            src=src.replace(key,r'''
    {
      static FILE *f9=std::fopen(std::getenv("E9_REC"),"wb");
      const auto &area9=tu.blocks[resCompID];
      uint32_t costs9[4]={~0u,~0u,~0u,~0u};
      for(unsigned t=0;t<2;t++)for(unsigned z=base+t*signMask;z<base+(t+1)*signMask;z++){
         uint32_t a=sgnPrdCosts[z]>>SIGN_PRED_MAX_NUM;
         if(a<costs9[2*t]){costs9[2*t+1]=costs9[2*t];costs9[2*t]=a;}
         else if(a<costs9[2*t+1])costs9[2*t+1]=a;
      }
      uint32_t meta9[]={
         uint32_t(tu.cs->slice->m_poc),uint32_t(area9.x),uint32_t(area9.y),uint32_t(resCompID),
         uint32_t(predSignPositions.size()),signIdx,uint32_t(signsPredArea[signIdx]),
         uint32_t(area9.width),uint32_t(area9.height),uint32_t(CU::isIntra(*tu.cu)),uint32_t(int(tu.cu->qp)+64),
         uint32_t(std::abs(qIndexes.at(signPos))),uint32_t(signPos.x),uint32_t(signPos.y),uint32_t(base),uint32_t(bool(bestPattern&signMask)),
         costs9[0],costs9[1],costs9[2],costs9[3],uint32_t(tu.numPredAreaSigns[resCompID]),uint32_t(tu.mtsIdx[resCompID])};
      std::fwrite(meta9,sizeof(meta9),1,f9);
    }
'''+key)
        if name=='CABACReader.cpp':
            key='    signsPredArea[k] = m_binDecoder.decodeBin(ctxIdx'
            assert src.count(key)==2
            for suffix in ('Gt1','Eq1'):
                line=key+suffix+');'
                src=src.replace(line,line+r'''
    {
       static FILE *&f9=e9ParserFile();
       const auto& a9=tu.blocks[compID];
       uint32_t z[]={uint32_t(tu.cs->slice->m_poc),uint32_t(a9.x),uint32_t(a9.y),uint32_t(compID),uint32_t(numPredSigns),uint32_t(k),uint32_t(signsPredArea[k])};
       std::fwrite(z,sizeof(z),1,f9);
    }''')
            pos='void CABACReader::residual_coding_sign('
            assert src.count(pos)==1
            src=src.replace(pos,'static FILE *&e9ParserFile(){static FILE *f=std::fopen(std::getenv("E9_PARSE"),"wb");return f;}\n'+pos)
        if name=='DecSlice.cpp':
            key='    cabacReader.coding_tree_unit(cs, ctuArea, pic->m_prevQP, ctuRsAddr);'
            assert src.count(key)==1
            src=src.replace(key,key+r'''
    {
      static FILE *f9=std::fopen(std::getenv("E9_TILES"),"wb");
      std::fflush(nullptr);
      uint32_t z9[]={unsigned(slice->m_poc),ctuRsAddr};
      std::fwrite(z9,sizeof(z9),1,f9);
    }''')
        new=probe/name;new.write_text(src)
        args=shlex.split(v['command'])
        obj.append(str(new.with_suffix('.o')))
        subprocess.run(args[:args.index('-o')]+['-I'+str(path.parent),'-c',str(new),'-o',obj[-1]],check=True,cwd=bd)
    orig=bd/'source/App/DecoderApp'
    args=shlex.split((orig/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    args[args.index('-o')+1]=str(app)
    for i,path0 in enumerate(args):
        if not path0.endswith('.cpp.o') or (orig/path0).is_file():continue
        name=Path(path0).name[:-2]
        item,=[z for z in db if z['file'].endswith('/'+name) and '/DecoderApp.dir/'in z['command']]
        command=shlex.split(item['command']);dst=probe/(name+'.o')
        subprocess.run(command[:command.index('-o')]+['-c',item['file'],'-o',str(dst)],check=True,cwd=bd)
        args[i]=str(dst)
    args[1:1]=obj
    subprocess.run(args,check=True,cwd=orig)
    print('probe',sha(app),flush=True)
def one(job):
    tag,key,n,p=job
    dest=r/'sign'/key;dest.mkdir(parents=True,exist_ok=True)
    src=p/'input.bin'
    sign=dict(reader=sha(app),input=sha(src),frames=n)
    stamp=dest/'checked.json'
    if stamp.exists()and json.loads(stamp.read_text())['sign']==sign:
        data=json.loads(stamp.read_text())
        if all(sha(dest/f)==h for f,h in data['files'].items()):return key
    log=dest/'decode.log'
    env=dict(clean(),E9_REC=str(dest/'rec.u32'),E9_PARSE=str(dest/'parse.u32'),E9_TILES=str(dest/'ctu.u32'))
    with log.open('wb')as fp:subprocess.run([app,'-b',src],cwd=dest,env=env,stdout=fp,stderr=fp,check=True)
    md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',log.read_text())
    assert md==json.loads((p/'ready.json').read_text())['md5']and len(md)==n
    import numpy as np
    a=np.fromfile(dest/'parse.u32','<u4').reshape(-1,7)
    b=np.fromfile(dest/'rec.u32','<u4').reshape(-1,22)
    assert len(a)==len(b),(key,len(a),len(b))
    order=(a==b[:,:7]).all(axis=1)
    if not order.all():
        j=order.argmin()
        print('different order',j,a[j],b[j,:7])
    data=dict(sign=sign,files={f:sha(dest/f)for f in ('rec.u32','parse.u32','ctu.u32','decode.log')},count=len(a),ordered=int(order.sum()))
    stamp.write_text(json.dumps(data,indent=2))
    with stamp.open('rb')as fp:os.fsync(fp.fileno())
    print(key,len(a),int(order.sum()),flush=True)
    return key
def run(tags):
    with futures.ThreadPoolExecutor(3)as pool:
        list(pool.map(one,[v for v in cases()if v[0]in tags]))
if __name__=='__main__':
    if sys.argv[1]=='build':buildapp()
    else:run(sys.argv[1].split(','))

