from data import *
import tempfile,zipfile,sys
W=R.parents[1];dst=W.parent;D=W/'docs/experiments'
assert sha(W/'docs/external_inputs/TQ2.md')=='4a76094da9c1f33e3cc0b0d8c17c4fb68aa329b83cc631e33cd7aba0b7770187'
for ver in ('H8','D1','Z1'):
    for tag in ('HHI','source','repro'):
        f=dst/('TQ2-'+ver+'-'+tag+'.zip')
        with zipfile.ZipFile(f)as z:
            assert z.testzip() is None
            if tag=='repro':
                with tempfile.TemporaryDirectory()as t:
                    z.extractall(t)
                    if ver=='H8':script='TQ2-H8/proof.py'
                    else:script='TQ2-'+ver+'/verify.py'
                    js=['--cpp','--lean']if ver!='H8' else []
                    c=subprocess.run([sys.executable,str(P(t)/script),*js],cwd=t,capture_output=True,text=True)
                    if c.returncode:print(c.stderr[-800:]);c.check_returncode()
                    print(ver,c.stdout[-235:])
                    assert sha(P(t)/('TQ2-'+ver)/('TQ2-'+ver+'.pdf'))==sha(dst/('TQ2-'+ver+'.pdf'))
    print(ver,'release hashes and zip verification passed',flush=True)
for c in ('atg_tq2','atg_tq2_dq','atg_tq2_search'):
    for folder in [D/c,D/'results'/c]:
        assert (folder/'README.md').exists()
for ver,p,t in [('D1',R.parent/'atg_tq2_dq','D2A1'),('Z1',R,'D2B1')]:
    base=p/ver/'HHI'
    assert len(read(p/'native.csv'))==2
    for r in read(p/'native.csv'):
        folder=p/'closed'/r['case']
        assert sha(folder/'new.bin')==r['new_sha'] and sha(folder/'encoded.yuv')==sha(folder/'decoded.yuv')==r['dec_rec']==r['enc_rec']
        assert t in (folder/'enc.log').read_text() and t in (folder/'dec.log').read_text()
    plan=json.loads((p/'native-plan.json').read_text())
    assert all(sha(base/k)==v for k,v in plan['sha'].items())
    assert all(sha(W/'source/Lib'/sub)==sha(base/'source/Lib'/sub)for sub in ('CommonLib/Contexts.cpp','CommonLib/Contexts.inl','EncoderLib/BinEncoder.cpp','DecoderLib/BinDecoder.cpp'))
    assert all((base/'bin/release'/cmd).stat().st_size>0 for cmd in ['EncoderApp','DecoderApp','DecoderAnalyserApp'])
    print(ver,'verified frozen source, headers, native outputs, application builds')
