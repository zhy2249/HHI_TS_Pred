"""Recheck all published F2 tables and optionally the locally distributed bitstreams."""
import sys,hashlib,csv,json,math,tempfile
from pathlib import Path
from measure import digest,sources
from summary import summarize

root=Path(__file__).resolve().parents[2]
data=root/'docs/experiments/results/atg_e84_20261216'
def read(name):
    with (data/name).open() as fp:return list(csv.DictReader(fp))
def main(local=None):
    info=json.loads((data/'catalog.json').read_text())
    for f,h in info['inputs'].items():
        assert digest(root/f)==h,f
    if (root/'E84-F2-SHA256SUMS').is_file():
        assert digest(root/'E84-F2-SHA256SUMS')==info['manifest']
    with tempfile.TemporaryDirectory() as t:
        for tag in ['main','history','extra','confirmation/all32','confirmation/main']:
            p=data/tag
            m=json.loads((p/'meta.json').read_text())
            assert all(info['programs'][k]==v for k,v in m['hashes'].items())
            assert m['data']==info['streams']
            dest=Path(t)/tag
            summarize(p,dest)
            for name in ('summary.csv','cycles.csv','points.csv'):
                with (dest/name).open() as fp:actual=list(csv.DictReader(fp))
                listed=read(tag+'/'+name)
                assert len(actual)==len(listed)
                for a,b in zip(actual,listed):
                    for k,x in a.items():
                        if x!=b[k]:assert math.isclose(float(x),float(b[k]),abs_tol=1.e-9)
    obs=read('equivalence.csv')
    assert len(obs)==39 and sum(int(v['regular']) for v in obs)==23639647
    rows=read('reconstruction.csv')
    assert len(rows)==90 and sum(int(v['frames']) for v in rows)==1425
    assert all(v['md5_ok']==v['frames'] and v['f2_rec']==v['j1_rec'] and v['decoder_sha']==info['programs']['F2'] for v in rows)
    assert len(set((v['case'],v['profile']) for v in rows))==90
    enc=read('encoder.csv')[0]
    assert enc['candidate_sha']==enc['original_sha']
    assert len(read('gates.csv'))==18
    if local:
        assert digest(local/'cases.json')==info['streams']
        for case in sources(local,'all'):
            stored={v['profile']:v for v in rows if v['case']==case['case']}
            for k in ('0','1','3','5','6'):
                assert stored[k]['input_sha']==case[k]
    print('E8.4 F2 verification OK')
if __name__=='__main__':
    if not __debug__: raise SystemExit('Do not disable assertions')
    main(Path(sys.argv[1]) if len(sys.argv)>1 else None)
