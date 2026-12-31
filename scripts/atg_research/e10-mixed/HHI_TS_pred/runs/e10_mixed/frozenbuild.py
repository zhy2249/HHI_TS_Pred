from builds import *
def update(i):
 pkg=R/'fixed.zip'; assert sha(pkg)==load(R/'freeze.json')['new']
 new=R/f'prod{i}'
 new.mkdir(exist_ok=True)
 if not(new/'source').exists():
    with ZipFile(pkg)as z:z.extractall(new)
 d=make_folder(f'prod{i}',R/'frozen/source',i)
 if i==3:
    assert all(q.read_bytes()==(d/q.relative_to(R/'frozen')).read_bytes() for q in (R/'frozen/source').rglob('*')if q.is_file())
    with (d/'make.log').open('ab')as f:
        subprocess.run(['make','-j'],env=dict(os.environ,HHI_JOBS='4'),cwd=d,stdout=f,stderr=f,check=True)
 else:build(d,threads=4)
 b=d/'bin/release'
 for n in ['EncoderApp','DecoderApp']+(['DecoderAnalyserApp','SEIRemovalApp','CabacTraining','parcat']if i==3 else []):
    assert (b/n).is_file()
 put(d/'pass.json',{f.name:sha(f) for f in b.iterdir()if f.is_file()})
 print(time.ctime(),'release',i,flush=True)
if __name__=='__main__':
 for i in sys.argv[1:]:update(int(i))
