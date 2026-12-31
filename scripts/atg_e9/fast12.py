"""Same S10 coding law. Isolate a shortcut in the implementation of the E9-native decode path."""
from foundation import *
import shlex,shutil
from combine import inventory
from common_report import app_info
import check_native
ref=r/'versions/S10'
cpp='source/Lib/DecoderLib/BinDecoder.cpp'
d=r/'fast12'
def implementation(option):
    assert option in (1,2)
    original=(ref/'HHI'/cpp).read_text()
    source=original
    key='    const unsigned g = Atg82::families[ctxId];\n'
    assert original.count(key)==1
    i=original.index('    const unsigned lps = AtgE4::lps(m_range,used);')
    j=original.index('#if JVET_BJUT_ATG_E85',i)
    interval='\n'.join('  '+s if s else '' for s in original[i:j].splitlines())
    fast='''#if JVET_BJUT_ATG_E9 && JVET_BJUT_ATG_E85
    // Preserve the estimator, selected width, substream order, audit and history.
    if (path.mode>=19 && g==12 && path.a.inter)
    {
      const unsigned used=q;
'''+interval+'''
      path.history=AtgE4::advance(path.history,ctxId,y);
      path.lastRow=q;
      probModel.updatePath(y);
      m_binBuffer.addBin(y,ctxId);
      return y;
    }
'''
    if option==2:
        fast+='''    // Only the CP3 and E4 corrections participate in Level under S3 and later.
    if (path.mode>=19 && g==13)
    {
      Atg83Direct::Pending level;
      const auto &a=path.a;
      const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
      const unsigned proposal=a.inter && !(end && end<=16)
        ? Atg85::group13_U21(path,ctxId,q,probModel,level)
        : Atg85::group13_X51(path,ctxId,q,probModel,level);
      const unsigned raw=Atg85::adjustedProposal(path,ctxId,q,13,proposal);
      const unsigned used=path.response[13].predict(q,raw);
'''+interval+'''
      path.lastRow=q;
      path.response[13].update(q,y);
      level.finish(y);
      path.history=AtgE4::advance(path.history,ctxId,y);
      probModel.updatePath(y);
      m_binBuffer.addBin(y,ctxId);
      return y;
    }
'''
    fast+='#endif\n'
    return source.replace(key,key+fast)
def build(k):
    meta=app_info('S10')
    bd=w/'build/vscode-r'
    db=json.loads((bd/'compile_commands.json').read_text())
    selected,=[v for v in db if v['file'].endswith('/BinDecoder.cpp')and '/DecoderLib.dir/'in v['command']]
    folder=d/str(k);folder.mkdir(exist_ok=True,parents=True)
    source=folder/'BinDecoder.cpp';obj=folder/'BinDecoder.o'
    source.write_text(implementation(k))
    cmd=shlex.split(selected['command'])
    subprocess.run(cmd[:cmd.index('-o')]+['-I'+str((w/cpp).parent),'-c',source,'-o',obj],cwd=bd,check=True)
    cwd=bd/'source/App/DecoderApp'
    link=shlex.split((cwd/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(folder/'DecoderApp')
    link[link.index('-o'):link.index('-o')]=[str(obj)]
    subprocess.run(link,cwd=cwd,check=True)
    info=dict(source=sha(source),binary=sha(folder/'DecoderApp'),base=meta,k=k)
    (folder/'identity.json').write_text(json.dumps(info,indent=2))
    print('build',k,info['binary'],flush=True)
    subprocess.run(['sync','-f',d],check=True)
def cases12():
    wanted=['LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27','LB_PartyScene_s320_f32_q32','LB_KristenAndSara_s448_f32_q37']
    return [(sc,k,n,p)for sc,k,n,p in inventory()if k in wanted]
def run(k):
    folder=d/str(k)
    exe=folder/'DecoderApp'
    checked=[]
    for sc,name,n,p in cases12():
        bit=r/'s10_pairLite'/name/'stream.bin'
        dest=folder/name;prior=json.loads((r/'s10_pairLite'/name/'native/receipt.json').read_text())
        test=check_native.decode(exe,bit,dest,name,n,p,20)
        assert test['output']==prior['cur_sha'] and test['input']==prior['input']
        (dest/'rec.yuv').unlink()
        checked.append(test)
    assert len(checked)==4
    save(folder/'checks.csv',checked);print('checked',k,flush=True)
if __name__=='__main__':
    for line in (ref/'HHI/E9-SHA256SUMS').read_text().splitlines():
        h,key=line.split('  ',1)
        assert sha(w/key)==h,key
    for k in [1,2]:
        build(k);run(k)
