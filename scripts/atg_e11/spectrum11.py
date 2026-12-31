from common11 import *
import shlex,numpy as np
home=R/'spectrum';app=home/'Observer'
def insert(txt,side,lab=False):
    member='refinement::logstate'if lab else ('m_binDecoder.path.energy'if side=='D'else'm_path->energy')
    def add(key,text):
        nonlocal txt
        assert txt.count(key)==1,key
        if lab:line=key+'\n  '+member+'.'+text
        else:
            test='m_binDecoder.path.mode'if side=='D'else'm_path'
            line=key+'\n#if JVET_BJUT_ATG_E11\n  if('+test+'){'+member+'.'+text+'}\n#endif'
        txt=txt.replace(key,line)
    for fn,stage in [('last',6),('coef',8),('sign',10)]:
        line=next(t for t in txt.splitlines()if t.startswith('void CABAC')and '::residual_coding_'+fn+'('in t)
        add(line+'\n{',f'expose(tu,compID,{stage});')
    t=next(t for t in txt.splitlines()if t.strip().startswith('transform_unit_last(tu,')and ';'in t)
    txt=txt.replace(t,('#if JVET_BJUT_ATG_E11\n  if('+('m_binDecoder.path.mode'if side=='D'else'm_path')+'){'+member+'.fresh();}\n#endif\n'if not lab else member+'.fresh();\n')+t)
    key=next(t for t in txt.splitlines()if t.strip().startswith('if (m_') and 'a.rpos) = unsigned(cctx.scanPosLast()) + 1;'in t)
    add(key+'\n#endif','last[unsigned(compID)]=unsigned(cctx.scanPosLast())+1;')
    key='  for (; nextSigPos >= minSubPos && remRegBins >= MAX_REG_BINS; nextSigPos--)\n  {'
    add(key,'inspect(cctx,coeff,nextSigPos,remRegBins);')
    return txt
def build():
    home.mkdir(exist_ok=True)
    bd=W/'build/vscode-r';db=json.loads((bd/'compile_commands.json').read_text());objs=[]
    for file in ('BinDecoder.cpp','CABACReader.cpp'):
        d,=[z for z in db if z['file'].endswith('/'+file)and '/DecoderLib.dir/'in z['command']]
        f=P(d['file']);s='#include "E11Spectrum.h"\n#include "CommonLib/E11/Family.h"\nnamespace refinement {inline Spectrum logstate;}\n'+f.read_text()
        if file=='CABACReader.cpp':s=insert(s,'D',True)
        else:
            key='  probModel.update(bin);'
            log=r'''
  { const unsigned g=e11::families[ctxId];
    if((g>=10&&g<=13)||g==16){
      static FILE*fp=std::fopen(std::getenv("E11_SPEC"),"wb");
      uint16_t h[2]={uint16_t(ctxId),uint16_t(raw)};
      if(!fp||fwrite(h,4,1,fp)!=1||fwrite(refinement::logstate.a.data(),48,1,fp)!=1)std::abort();
    }
  }
'''
            assert s.count(key)==1
            s=s.replace(key,log+key)
        dst=home/file;write(dst,s)
        cmd=shlex.split(d['command']);obj=dst.with_suffix('.o')
        cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(T),'-c',str(dst),'-o',str(obj)]
        subprocess.run(cmd,check=True,cwd=bd);objs.append(str(obj))
    cwd=bd/'source/App/DecoderApp'
    cmd=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(app);cmd[cmd.index('-o'):cmd.index('-o')]=objs
    subprocess.run(cmd,check=True,cwd=cwd)
    write(home/'observe.sha',sha(app)+' '+sha(T/'E11Spectrum.h'));sync()
def collect(arg):
    sc,k,n,p=arg[:4]
    dest=home/'trace'/k;dest.mkdir(exist_ok=True,parents=True)
    old=arg[4] if len(arg)>4 else R4/'quad/trace'/k;bit=p/'input.bin';raw=dest/'records.bin'
    h=(home/'observe.sha').read_text();data=dest/'result.json'
    assert h==sha(app)+' '+sha(T/'E11Spectrum.h')
    if data.exists():
        proof=json.loads(data.read_text())
        if proof['src']==sha(bit) and proof['pair']==h and proof['values']==sha(raw):return proof
    with (dest/'decode.log').open('wb')as f:subprocess.run([app,'-b',bit],cwd=dest,stdout=f,stderr=f,env=dict(clean(),E11_SPEC=str(raw)),check=True)
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(dest/'decode.log').read_text())==json.loads((p/'ready.json').read_text())['md5']
    a=np.fromfile(raw,'u1').reshape(-1,52);meta=a[:,:4].view('<u2');i0=0
    for i in range(n):
        e=np.fromfile(old/f'{i}.events','<u2').reshape(-1,29)
        c=e[:,0]
        v=e[((c>=175)&(c<1103))|((c>=1125)&(c<1203))|((c>=1299)&(c<1307)),:2]
        assert np.array_equal(v,meta[i0:i0+len(v)])
        a[i0:i0+len(v),4:].copy().tofile(dest/f'{i}.spectrum')
        i0+=len(v)
    assert i0==len(a)
    proof=dict(case=k,src=sha(bit),pair=h,frames=n,points=len(a),values=sha(raw))
    write(data,json.dumps(proof));sync();print(sc,k,n,i0,flush=True);return proof
def stage():
    if not app.is_file()or not(home/'observe.sha').is_file():build()
    for scopes in [FITTING,DEV,PRIMARY+CHECK]:
        sets=list(sources(scopes))
        with futures.ThreadPoolExecutor(2)as pool:checks=list(pool.map(collect,sets))
        write(home/(scopes[0]+'.seal'),json.dumps(checks));sync()
if __name__=='__main__':stage()

