"""Optional independent verification of decoded samples from the local short-stream bundle."""
import argparse,os,csv,tempfile,hashlib,subprocess,re,concurrent.futures as pool
from pathlib import Path
def digest(p):
    h=hashlib.sha256()
    with p.open('rb')as fp:
        for b in iter(lambda:fp.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def verify():
    if not __debug__:raise RuntimeError('run Python without -O')
    root=Path(__file__).resolve().parents[2]
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--decoder',type=Path,default=root/'bin/release/DecoderApp')
    args.add_argument('--streams',type=Path,default=root.parent/'E9-S16-streams')
    args.add_argument('--profile',type=int,nargs='+',choices=range(31,36),default=[35])
    args.add_argument('--jobs',type=int,default=1,choices=range(1,5))
    a=args.parse_args();exe=a.decoder.resolve();media=a.streams.resolve()
    if not exe.is_file()or not media.is_dir():raise SystemExit('Extract E9-S16-streams-local.zip and build DecoderApp first')
    folder=root/'docs/experiments/results/atg_e9_20261217/part10'
    with (folder/'checks.csv').open() as f:rows=[v for v in csv.DictReader(f) if int(v['profile']) in a.profile]
    assert len(rows)==61*len(set(a.profile))
    assert len({(v['case'],v['profile']) for v in rows})==len(rows)
    def sample(v):
        source=media/v['case']/(v['algorithm']+'.bin')
        assert source.resolve().is_relative_to(media) and digest(source)==v['input'],source
        env={k:v for k,v in os.environ.items()if not k.startswith('HHI_ATG_')}
        with tempfile.TemporaryDirectory()as d:
            path=Path(d)/'sample.yuv'
            z=subprocess.run([exe,'-b',source,'-o',path],capture_output=True,env=env,cwd=d,check=True)
            text=(z.stdout+z.stderr).decode(errors='replace')
            assert f"ATG E9 SPS profile={v['profile']}\n"in text
            assert len(re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',text))==int(v['frames'])
            assert digest(path)==v['output']==v['cur_sha'],v['case']
            return int(v['frames'])
    print('decoder',digest(exe),flush=True)
    with pool.ThreadPoolExecutor(a.jobs)as executor:frames=sum(executor.map(sample,rows))
    assert frames==1131*len(set(a.profile))
    print('sample verification passed',sorted(set(a.profile)),len(rows),'streams',frames,'frames')
if __name__=='__main__':verify()
