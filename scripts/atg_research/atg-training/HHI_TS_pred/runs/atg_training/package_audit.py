from regression import *
import zipfile
def proof():
 c=R/'clean/HHI'
 app=c/'bin/release'
 meta=json.loads((R/'artifact.json').read_text())
 for z,u in meta.items():assert sha(W.parent/z)==u['hash']
 p=R/'plain.inl';tool=app/'CabacModelTraining'
 assert sha(p)==sha(c/'source/Lib/CommonLib/E10ModelWeights.inl')
 assert (app/'CabacTraining').exists()and (app/'DecoderAnalyserApp').exists()
 assert 'Built target CabacModelCollect'not in (R/'clean.log').read_text()
 assert 'Built target CabacModelTraining'in (R/'clean.log').read_text()
 assert all(f'wrong'not in t for t in (R/'recert.log').read_text().splitlines())
 masks=(R/'othertags.log').read_text()
 assert len(masks.splitlines())==6 and masks.count('different tag rejected')==6
 out=[]
 for name in ('init','trained'):
    for d in sorted((R/f'verify/{name}').glob('g?/*/pass.json')):
        row=json.loads(d.read_text());g=row['group'];cfg=row['configuration']
        assert row['rec']==sha(d.parent/'out.yuv')==sha(d.parent/'enc.yuv')==sha(X/f'pilot/{cfg}/old0/rec.yuv')
        assert row['stream']==sha(d.parent/'v.bin')
        assert (d.parent/'dec.log').read_text().count('(OK)')==row['frames']
        if cfg=='RA':assert row['seek']==9
        if name=='init':
            assert row['stream']==sha(X/f'pilot/{cfg}/prod{g}/v.bin')
        else:
            assert row['stream']!=sha(X/f'pilot/{cfg}/prod{g}/v.bin')
            log=(d.parent/'dec.log').read_text()
            assert log.count('E10 tuned weights=')==(1 if cfg=='LB'else 2)
            expected=base((R/f'fit-final{g}.txt').read_text())[3+g-1][2]
            assert f'E10 tuned weights={expected}'in log
        out.append(row)
 assert len(out)==14
 writecsv(R/'native.csv',out)
 recs=[]
 with tempfile.TemporaryDirectory(dir=R)as t:
    d=P(t);start=p
    for i in (1,2,3):
        manifest=R/f'examples/g{i}/manifest.tsv'
        new=d/f'{i}.inl';cmd=[tool,'fit','--group',str(i),'--initial',start,'--manifest',manifest,'--out',new]
        before=resource.getrusage(resource.RUSAGE_CHILDREN);t0=time.monotonic()
        txt=invoke(cmd);duration=time.monotonic()-t0
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        x=base(txt)
        assert len(x)==6
        for j in (0,1,2):assert (x[j]!=x[j+3])==(j+1==i)
        assert x[2+i]==base((R/f'fit-final{i}.txt').read_text())[2+i]
        assert 'split=test'not in txt
        assert sha(R/f'samples_check/g{i}/result.inl')==sha(R/f'fitted/g{i}.inl')
        assert sha(R/f'samples_check/g{i}/base.inl')==sha(p)
        assert 'PASS'in(R/f'cli{i}.log').read_text()
        recs.append(dict(group=i,original_id=x[i-1][1],new_id=x[2+i][1],seed_tag=x[i-1][2],updated_tag=x[2+i][2],changes=int(re.search('changed_cells=(\\d+)',txt)[1]),weight_file=sha(R/f'fitted/g{i}.inl'),cpu_s=after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime,wall_s=duration))
        start=new
    synced(R/'fitted/combined.inl',start.read_bytes())
    again=d/'copy.inl';invoke([tool,'export','--initial',start,'--out',again]);assert sha(start)==sha(again)
 writecsv(R/'candidates.csv',recs)
 print('chain, export, 14 native and independent checks passed')
 if len(out)!=14:raise ValueError
if __name__=='__main__':proof()
