from common102 import *
from deploy_compact import readrule,expanded
from rom102 import compile_image
profiles=['W1','U1','V3','V2','U2','R3','P2','R2','K0','K1','L2','P3','P4','V1','P1','R1']
def resource(tag,home):
    base=R/'versions'/tag
    lib=base/'HHI/source/Lib/CommonLib'
    exe=base/'DecoderApp';src=lib/'E102Engine.cpp'
    assert sha(exe)==json.loads((base/'identity.json').read_text())['apps']['DecoderApp']
    assert sha(base/'HHI/E102-SHA256SUMS')==json.loads((base/'identity.json').read_text())['pack']
    subprocess.run(['sha256sum','--status','-c','E102-SHA256SUMS'],cwd=base/'HHI',check=True)
    bd=W/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
    import shlex
    flags=sum([shlex.split(x.split(' = ')[1].replace(str(W)+'/source/',str(base/'HHI')+'/source/').replace(str(W)+'/thirdparty/',str(base/'HHI')+'/thirdparty/')) for x in bd.read_text().splitlines()if x.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS ='))],[])
    cc=['g++','-I'+str(lib.parent),'-I'+str(lib),*flags]
    dest=R/'resource';dest.mkdir(exist_ok=True);prog=dest/('check'+tag)
    subprocess.run(cc+[T/'memory102.cpp','-o',prog],check=True)
    f=dest/(tag+'.family')
    status=subprocess.check_output([prog,f],text=True).strip().split()
    state,view,evidence,trail,mem,point,ctx,moment=map(int,status)
    assert state<=512
    compileto=dest/(tag+'.o')
    subprocess.run(cc+['-c',src,'-o',compileto],check=True)
    symbols=subprocess.check_output(['nm','-SC',compileto],text=True)
    def sym(n):
        x=[z for z in symbols.splitlines()if z.endswith(n)]
        assert len(x)==1,(tag,n,x[:1])
        return int(x[0].split()[1],16)
    table=sym('e102::coeff');families=sym('e102::families')
    sz=subprocess.check_output(['size','-A',compileto],text=True)
    txt=sum(int(q.split()[1])for q in sz.splitlines()if q.startswith('.text'))
    ro=sum(int(q.split()[1])for q in sz.splitlines()if q.startswith('.rodata'))
    info=json.loads((R/tag/'version.json').read_text())
    rom=compile_image(f.read_bytes(),R/info['phase']/info['model'],info,home)
    assert table==rom['flat_coeff'] and families==1362
    obj=src.read_text();top=obj[obj.index('coeff[][',0):];arr=top[top.index('={')+2:top.index('};')]
    listed=bytes(int(q)for q in re.findall(r'-?\d+',arr))
    assert listed==b''.join((home/(tag+'.rom')).read_bytes()[1508+i*52+20:1508+(i+1)*52] for i in range(rom['packets']))
    lines=(lib/'E102/Node.h').read_text();allnew=lines+'\n'.join(t.read_text()for t in (lib/'E102').glob('*.h'))+obj
    deny=['getRefPic(','getRecoBuf(','getPredBuf(','getMotionInfo(','getQtDepthInfo(','getRecoBufRef','getRecoBufBefore','getOrgBuf(','RefPicList','sampleBase(','texture9','queryLabels(','labels9','e10Labels','m_refPic','m_poc','m_pcPic','m_mv[']
    assert not any(x in allnew for x in deny)
    rel=['source/Lib/CommonLib/Picture.h','source/Lib/CommonLib/Picture.cpp','source/Lib/CommonLib/Contexts.inl','source/Lib/CommonLib/Contexts.h','source/Lib/CommonLib/Unit.h','source/Lib/CommonLib/Slice.h']
    if tag=='K1':rel.remove('source/Lib/CommonLib/Contexts.h')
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
    z=dict(version=tag,static_table=table,context_family=families,compiled_rodata=ro,compiled_code=txt,decoder_file=exe.stat().st_size,per_stream=state,view=view,evidence=evidence,trail=trail,past=mem,point_temp=point,base_ctx=ctx,moment=moment,base_files=len(rel),screened=len(deny),delta_sha=hashlib.sha256(extra.encode()).hexdigest(),archive=sha(base/'HHI/E102-SHA256SUMS'))
    print(tag,state,rom['flat'],rom['comparison_mean'],flush=True)
    return z,rom
def test():
    home=R/'rom';home.mkdir(exist_ok=True)
    a=[];b=[]
    for t in sys.argv[1:]or profiles:
        x,y=resource(t,home);a.append(x);b.append(y)
    dump(home/'summary.csv',b);dump(home/'measure.csv',a);sync()
if __name__=='__main__':test()


