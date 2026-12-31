from native11 import *
import numpy as np
base=R/'rank'
def build():
    base.mkdir(exist_ok=True)
    if (base/'identity.json').is_file():return
    f=W/'source/Lib/CommonLib/TrQuant.cpp'
    s=subprocess.check_output(['git','show','580c5bc:source/Lib/CommonLib/TrQuant.cpp'],text=True)
    i=s.index('  return true;',s.index('bool TrQuant::recCoeffSigns('))
    code=r'''
  // E11, original decision and reconstruction. Position order is unchanged.
  {
    static FILE *fp=[](){const auto *v=std::getenv("E11_SIGN");return v?std::fopen(v,"wb"):nullptr;}();
    if(fp&&!tu.cs->pcv->isEncoder){
      const int m=int(predSignPositions.size());if(m>4||m<1)std::abort();
      const auto &a=tu.blocks[resCompID];
      uint32_t r[40]{};
      r[0]=tu.cs->slice->m_poc;r[1]=resCompID;r[2]=tu.cs->slice->m_iSliceQp+64;
      r[3]=int(CU::isIntra(*tu.cu));r[4]=a.width;r[5]=a.height;r[6]=tu.lastPos[resCompID]+1;
      r[7]=m;r[8]=numDecodedPredSigns;r[9]=base;r[10]=tu.jointCbCr;
      for(int j=0;j<m;j++){
        const auto pos=predSignPositions[j];r[11]=(r[11]<<1)+unsigned(signsPredArea[j]);
        r[12+j]=std::abs(qIndexes.at(pos));r[16+j]=pos.x+256*pos.y;
        r[20+j]=std::abs(qCoefffs.at(pos));
      }
      for(int j=0;j<(1<<m);j++)r[24+j]=sgnPrdCosts[j];
      if(std::fwrite(r,sizeof(r),1,fp)!=1)std::abort();
    }
  }
'''
    s=s[:i]+code+s[i:];write(f,s)
    with (R/'rank-build.log').open('w')as out:subprocess.run(['make','-j'],cwd=W,env=dict(clean(),HHI_JOBS='4'),stdout=out,stderr=out,check=True)
    shutil.copy2(W/'bin/release/DecoderApp',base/'DecoderApp')
    write(base/'identity.json',json.dumps({'sha':sha(base/'DecoderApp'),'source':sha(f)}));sync()
def run(case):
    sc,k,n,p=case;app=base/'DecoderApp';dest=base/k;dest.mkdir(exist_ok=True)
    z=dest/'ok.json';file=dest/'sign.bin'
    h=sha(app);assert h==json.loads((base/'identity.json').read_text())['sha']
    if z.exists():
        try:
            d=json.loads(z.read_text())
            if d['decoder']==h and d['input']==sha(p/'input.bin')and d['hash']==sha(file):return d
        except (ValueError,OSError):pass
    s,_,_=exec_checked([app,'-b',p/'input.bin'],dest,env=dict(clean(),E11_SIGN=str(file)))
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)==json.loads((p/'ready.json').read_text())['md5']
    a=np.fromfile(file,'<u4').reshape(-1,40)
    assert len(a)>0 and a[:,7].min()>0 and a[:,7].max()<=4
    for j in range(1,5):
        b=a[a[:,7]==j]
        assert np.all((b[:,24:24+(1<<j)]&255)==np.arange(1<<j))
        assert (b[:,9:10]<(1<<j)).all()
        assert np.all(b[:,12:11+j]>=b[:,13:12+j])
        assert np.array_equal((b[:,11]==0),np.argmin(b[:,24:24+(1<<j)],axis=1)==b[:,9])
    data=dict(scope=sc,case=k,n=n,count=len(a),coded=int(a[:,7].sum()),hash=sha(file),decoder=h,input=sha(p/'input.bin'))
    write(z,json.dumps(data));sync();print(k,len(a),flush=True);return data
if __name__=='__main__':
    build();items=list(sources(FITTING+DEV+PRIMARY+CHECK))
    run(items[0])
    with futures.ThreadPoolExecutor(2)as pool:data=list(pool.map(run,items))
    assert len(data)==69
    dump(R/'ranks.csv',data);sync()
