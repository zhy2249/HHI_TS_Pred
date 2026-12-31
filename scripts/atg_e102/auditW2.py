"""Final identity, software footprint, exact 2f re-emission and source bundles for W2."""
from core102 import *
import zip102,inspect102
from deploy_compact import common,put
import zipfile
def confirm():
    tag='W2';p=R/'versions/W2';a=R/'W2'
    assert len(rows(a/'decoded.csv'))==48
    old=R/'versions/W1/HHI';new=p/'HHI'
    def identity(z):return {x[66:]:x[:64]for x in (z/'E102-SHA256SUMS').read_text().splitlines()}
    ref,chk=identity(old),identity(new);assert ref.keys()==chk.keys()
    assert [t for t in ref if ref[t]!=chk[t]]==['source/Lib/CommonLib/E102Engine.cpp']
    add(fin,'W2_identity.json',p/'identity.json');add(fin,'W2_decoded.csv',a/'decoded.csv')
    v,s=inspect102.resource('W2',R/'rom')
    for ext in ['.rom','.tight']:
        assert sha(R/'rom'/('W2'+ext))==sha(R/'rom'/('W1'+ext))
    dump(fin/'W2_resource.csv',[v]);dump(fin/'W2_logic.csv',[s])
    src=R/'segments/probe.yuv';cfg=new/'cfg'
    b=a/'smoke.bin'
    with tempfile.TemporaryDirectory(dir=a)as tmp:
        y=P(tmp)/'out.yuv';dec=P(tmp)/'check.yuv'
        x=checkapp(tag,'EncoderApp')
        t,_,_=exec_checked([x,'-c',cfg/'encoder_lowdelay_nx2High.cfg','-c',cfg/'per-sequence/RaceHorsesC.cfg','-i',src,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',b,'-o',y],a,'encoder.log')
        assert 'revision=W2 profile=1'in t
        anchor=next(x for x in rows(R/'serial/check.csv')if x['candidate']=='W1')
        assert sha(b)==anchor['stream']and sha(y)==anchor['samples']
        for exe in ['DecoderApp','DecoderAnalyserApp']:
            t,_,_=exec_checked([checkapp(tag,exe),'-b',b,'-o',dec],a,exe+'.log')
            assert 'revision=W2 profile=1'in t and t.count('(OK)')==2 and sha(dec)==sha(y)
        write(fin/'W2_emission.json',json.dumps(dict(stream=sha(b),samples=sha(y),anchor='W1',same_model=sha(R/'rom/W2.rom')),indent=1))
    for root,name in [(p,'HHI'),(new,'source')]:
        files=[x for x in (root/name).rglob('*')if x.is_file()]
        zip102.archive(root,files,'E102-W2-'+name+'.zip')
    # W1 remains the independently rebuilt reference profile in the live tree.
    branch=common/'E102Engine.cpp'
    assert sha(W/branch)in (sha(new/branch),sha(old/branch))
    put(branch,(old/branch).read_text());sync()
    with (R/'rebuild-W1.log').open('wb')as fp:subprocess.run(['make','-j'],cwd=W,stdout=fp,stderr=fp,check=True,env=clean())
    for app in ['DecoderApp','EncoderApp','DecoderAnalyserApp']:
        assert sha(W/'bin/release'/app)==sha(checkapp('W1',app))
    for name,v in ref.items():
        assert sha(W/name)==v,name
    print('working tree matches W1 frozen release',flush=True);sync()
if __name__=='__main__':confirm()
