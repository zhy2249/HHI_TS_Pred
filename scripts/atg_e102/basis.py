from reach import *
import carrier_native
old=R/'Carrier';new=R/'Basis'
p=json.loads((old/'plan.json').read_text());assert all(sha(old/f)==q for f,q in p['hashes'].items())
for tag in ('raw','parallel','matched','linked'):
    (new/tag).mkdir(exist_ok=True,parents=True)
    for i in range(20):
        if i!=18:shutil.copyfile(old/tag/f'{i}.code',new/tag/f'{i}.code')
compile_cpp('fit18')
subprocess.run([R/'fit18',R,'Basis'],env=dict(clean(),OMP_NUM_THREADS='1'),check=True)
for k in ('frozen','shared'):
    if not (new/k).exists():(new/k).symlink_to(new/'parallel',target_is_directory=True)
for m in ('raw','parallel','linked','matched'):
    for file in (new/m).glob('*.code'):
        ids={int(j)for t in file.read_text().splitlines()[1::2]for j in t.split()[2::2]}
        assert not ids.intersection({100,101,104,106,107,108,109,204,207,228})
        if m in ('parallel','matched'):assert not ids.intersection({1,34,108,109,110,111,196,198,199,206,207,228,229})
seal('Basis',[(m,k,q+256)for m,k,q in p['modes']],dict(removed=[204,207],retrained=[18]))
replay('Basis')
carrier_native.run('K0',False);carrier_native.run('K1',True)

