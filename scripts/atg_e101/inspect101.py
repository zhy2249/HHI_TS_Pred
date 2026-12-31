from cohort import *
from rom101 import compile_image
profiles={'A1':('A','pair',0x7102,6),'C1':('B','peak',0x7406,6),'D1':('D','edge',0x7501,6),'E1':('E','history',0x7601,6),'E2':('E','carry',0x7602,6),'F1':('F','width',0x7701,7),'F2':('F','compact',0x7702,7),'G1':('G','width',0x7801,8)}
def resource(tag,home):
    base=R/'versions'/tag
    lib=base/'HHI/source/Lib/CommonLib'
    exe=base/'DecoderApp';src=lib/'E101Engine.cpp'
    assert sha(exe)==json.loads((base/'identity.json').read_text())['apps']['DecoderApp']
    assert sha(base/'HHI/E101-SHA256SUMS')==json.loads((base/'identity.json').read_text())['pack']
    subprocess.run(['sha256sum','--status','-c','E101-SHA256SUMS'],cwd=base/'HHI',check=True)
    bd=W/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
    import shlex
    flags=sum([shlex.split(x.split(' = ')[1].replace(str(W)+'/source/',str(base/'HHI')+'/source/').replace(str(W)+'/thirdparty/',str(base/'HHI')+'/thirdparty/')) for x in bd.read_text().splitlines()if x.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS ='))],[])
    cc=['g++','-I'+str(lib.parent),'-I'+str(lib),*flags]
    dest=R/'resource';dest.mkdir(exist_ok=True);prog=dest/('check'+tag)
    subprocess.run(cc+[T/'memory.cpp','-o',prog],check=True)
    f=dest/(tag+'.family')
    status=subprocess.check_output([prog,f],text=True).strip().split()
    state,view,evidence,region,mem=map(int,status)
    assert state<=1024
    compileto=dest/(tag+'.o')
    subprocess.run(cc+['-c',src,'-o',compileto],check=True)
    symbols=subprocess.check_output(['nm','-SC',compileto],text=True)
    def sym(n):
        x=[z for z in symbols.splitlines()if z.endswith(n)]
        assert len(x)==1,(tag,n,x[:1])
        return int(x[0].split()[1],16)
    table=sym('e101::coeff');families=sym('e101::families')
    sz=subprocess.check_output(['size','-A',compileto],text=True)
    txt=sum(int(q.split()[1])for q in sz.splitlines()if q.startswith('.text'))
    ro=sum(int(q.split()[1])for q in sz.splitlines()if q.startswith('.rodata'))
    model,choice,sig,n=profiles[tag]
    rom=compile_image(f.read_bytes(),R/model/choice,tag,sig,n,home/f'{tag}.rom')
    assert table==rom['flat_coeff'] and families==1362
    obj=src.read_text();top=obj[obj.index('coeff[][',0):];arr=top[top.index('={')+2:top.index('};')]
    listed=[int(q)for q in re.findall(r'-?\d+',arr)]
    weights=[int(q)for i in range(20)for row in (R/model/choice/(str(i)+'.code')).read_text().splitlines()[2::2]for q in row.split()]
    assert weights==listed
    lines=(lib/'E101/Node.h').read_text();allnew=lines+'\n'.join(t.read_text()for t in (lib/'E101').glob('*.h'))+obj
    deny=['getRefPic(','getRecoBuf(','getPredBuf(','getMotionInfo(','getQtDepthInfo(','getRecoBufRef','getRecoBufBefore','getOrgBuf(','RefPicList','sampleBase(','texture9','queryLabels(','labels9','e10Labels','m_refPic','m_poc','m_pcPic','m_mv[']
    assert not any(x in allnew for x in deny)
    rel=['source/Lib/CommonLib/Picture.h','source/Lib/CommonLib/Picture.cpp','source/Lib/CommonLib/Contexts.inl','source/Lib/CommonLib/Contexts.h','source/Lib/CommonLib/Unit.h','source/Lib/CommonLib/Slice.h']
    for name in rel:assert (base/'HHI'/name).read_bytes()==subprocess.check_output(['git','show','813731b:'+name],cwd=W)
    extra=[]
    for part,file in [('Encoder','Writer'),('Decoder','Reader')]:
        name='source/Lib/'+part+'Lib/CABAC'+file+'.cpp'
        import difflib
        after=(base/'HHI'/name).read_text().splitlines()
        prev=subprocess.check_output(['git','show','813731b:'+name],cwd=W,text=True).splitlines()
        extra.extend(s for s in difflib.unified_diff(prev,after,n=0)if s.startswith('+')and not s.startswith('+++'))
    extra='\n'.join(extra)
    assert not any(x in extra for x in deny+['currentSplitPred','pColPic'])
    z=dict(version=tag,static_table=table,context_family=families,compiled_rodata=ro,compiled_code=txt,decoder_file=exe.stat().st_size,per_stream=state,view=view,evidence=evidence,node_copy=region,past=mem,base_files=len(rel),screened=len(deny),delta_sha=hashlib.sha256(extra.encode()).hexdigest(),archive=sha(base/'HHI/E101-SHA256SUMS'))
    print(tag,z,rom,flush=True)
    return z,rom
def test():
    home=R/'rom';home.mkdir(exist_ok=True)
    a=[];b=[]
    for t in sys.argv[1:]or profiles:
        x,y=resource(t,home);a.append(x);b.append(y)
    dump(home/'summary.csv',b);dump(home/'measure.csv',a);sync()
if __name__=='__main__':test()

