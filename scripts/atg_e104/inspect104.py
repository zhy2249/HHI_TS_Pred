from common104 import *
from dag103 import decode,collect
from foot104 import compile_image
profiles='J1 K1 K2 K3 L1 L2 L3 L4 M1 M2 M3 M4'.split()
def resource(tag,home):
    base=R/'versions'/tag
    lib=base/'HHI/source/Lib/CommonLib'
    exe=base/'DecoderApp';src=lib/'E104Engine.cpp'
    assert sha(exe)==json.loads((base/'identity.json').read_text())['apps']['DecoderApp']
    assert sha(base/'HHI/E104-SHA256SUMS')==json.loads((base/'identity.json').read_text())['pack']
    subprocess.run(['sha256sum','--status','-c','E104-SHA256SUMS'],cwd=base/'HHI',check=True)
    bd=W/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
    import shlex
    flags=sum([shlex.split(x.split(' = ')[1].replace(str(W)+'/source/',str(base/'HHI')+'/source/').replace(str(W)+'/thirdparty/',str(base/'HHI')+'/thirdparty/')) for x in bd.read_text().splitlines()if x.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS ='))],[])
    cc=['g++','-I'+str(lib.parent),'-I'+str(lib),*flags]
    dest=R/'resource';dest.mkdir(exist_ok=True);prog=dest/('check'+tag)
    h=(lib/'E104/State.h').read_text()
    cc.extend(['-DTRAIL_SIZE='+('sizeof(Trail)' if 'struct Trail' in h else 'size_t(0)'),'-DMOMENT_SIZE='+('sizeof(Moment)' if tag=='A1'else 'sizeof(Cell)')])
    subprocess.run(cc+[T/'memory104.cpp','-o',prog],check=True)
    f=dest/(tag+'.family')
    status=subprocess.check_output([prog,f],text=True).strip().split()
    state,view,evidence,trail,mem,point,ctx,moment=map(int,status)
    assert state<=256
    compileto=dest/(tag+'.o')
    subprocess.run(cc+['-c',src,'-o',compileto],check=True)
    symbols=subprocess.check_output(['nm','-SC',compileto],text=True)
    def sym(n):
        x=[z for z in symbols.splitlines()if z.endswith(n)]
        assert len(x)==1,(tag,n,x[:1])
        return int(x[0].split()[1],16)
    table=sym('e104::cells');families=sym('e104::families')
    sz=subprocess.check_output(['size','-A',compileto],text=True)
    txt=sum(int(q.split()[1])for q in sz.splitlines()if q.startswith('.text'))
    ro=sum(int(q.split()[1])for q in sz.splitlines()if q.startswith('.rodata'))
    info=json.loads((R/tag/'version.json').read_text())
    rom=compile_image(f.read_bytes(),R/info['phase']/info['model'],info,home)
    assert table==info.get('cells',rom['flat_coeff']) and families==1362
    obj=src.read_text();top=obj[obj.index('cells[]',0):];arr=top[top.index('={')+2:top.index('};')]
    listed=bytes(int(q)for q in re.findall(r'-?\d+',arr))
    image=(home/(tag+'.rom')).read_bytes()
    chunks=[];j=0
    for g in range(20):
        for low,s,key,vec in decode(R/info['phase']/info['model']/f'{g}.code'):
            u=image[288+j*26+14:288+(j+1)*26];j+=1
            hard=bytes(x-low for x in vec)
            assert all(((int.from_bytes(u,'little')>>(3*i))&7)<<s==v for i,v in enumerate(hard))
            chunks.append(hard if g in info.get('direct',[])else u)
    assert listed==b''.join(chunks)+bytes(3)
    final=subprocess.check_output(['size','-A',exe],text=True)
    exe_text=sum(int(q.split()[1])for q in final.splitlines()if q.startswith('.text'))
    exe_ro=sum(int(q.split()[1])for q in final.splitlines()if q.startswith('.rodata'))
    insns=subprocess.check_output(['objdump','-dC',compileto],text=True)
    opcode=len(re.findall(r'^\s*[0-9a-f]+:\s+(?:[a-f0-9]{2} )+\s*\t[a-z]',insns,re.M))
    assert opcode>100
    assert len(listed)==table
    lines=(lib/'E104/Node.h').read_text();allnew=lines+'\n'.join(t.read_text()for t in (lib/'E104').glob('*.h'))+obj
    deny=['getRefPic(','getRecoBuf(','getPredBuf(','getMotionInfo(','getQtDepthInfo(','getRecoBufRef','getRecoBufBefore','getOrgBuf(','RefPicList','sampleBase(','texture9','queryLabels(','labels9','e10Labels','m_refPic','m_poc','m_pcPic','m_mv[']
    assert not any(x in allnew for x in deny)
    rel=['source/Lib/CommonLib/Picture.h','source/Lib/CommonLib/Picture.cpp','source/Lib/CommonLib/Contexts.inl','source/Lib/CommonLib/Contexts.h','source/Lib/CommonLib/Unit.h','source/Lib/CommonLib/Slice.h']
    for name in rel:assert (base/'HHI'/name).read_bytes()==subprocess.check_output(['git','show','e25ebd60e3d:'+name],cwd=W)
    extra=[]
    for part,file in [('Encoder','Writer'),('Decoder','Reader')]:
        name='source/Lib/'+part+'Lib/CABAC'+file+'.cpp'
        import difflib
        after=(base/'HHI'/name).read_text().splitlines()
        prev=subprocess.check_output(['git','show','e25ebd60e3d:'+name],cwd=W,text=True).splitlines()
        extra.extend(s for s in difflib.unified_diff(prev,after,n=0)if s.startswith('+')and not s.startswith('+++'))
    extra='\n'.join(extra)
    assert not any(x in extra for x in deny+['currentSplitPred','pColPic'])
    z=dict(version=tag,disassembly=opcode,decoder_text=exe_text,decoder_ro=exe_ro,static_table=table,context_family=families,compiled_rodata=ro,compiled_code=txt,decoder_file=exe.stat().st_size,per_stream=state,view=view,evidence=evidence,trail=trail,past=mem,point_temp=point,base_ctx=ctx,moment=moment,base_files=len(rel),screened=len(deny),delta_sha=hashlib.sha256(extra.encode()).hexdigest(),archive=sha(base/'HHI/E104-SHA256SUMS'))
    print(tag,state,rom['flat'],rom['cmp_mean'],flush=True)
    return z,rom
def test():
    home=R/'rom';home.mkdir(exist_ok=True)
    (R/'resource').mkdir(exist_ok=True);compile_cpp('bit_counts')
    with (R/'resource/bit_counts.csv').open('w')as fp:subprocess.run([R/'bit_counts',R,','.join(PRIMARY)],check=True,stdout=fp)
    a=[];b=[]
    for t in sys.argv[1:]or profiles:
        for _ in range(450):
            if (R/t/'decoded.csv').exists():break
            time.sleep(3)
        assert (R/t/'decoded.csv').exists(),t
        x,y=resource(t,home);a.append(x);b.append(y)
    import abi104
    sys.argv=[sys.argv[0]]+list(sys.argv[1:]or profiles)
    abi104.measure()
    dump(home/'summary.csv',b);dump(home/'measure.csv',a);sync()
if __name__=='__main__':test()




