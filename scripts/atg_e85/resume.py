"""Resume only when previous workers have exited. Validate every completed native point."""
from pathlib import Path
import sys,time,concurrent.futures as cf,json,os,shutil
from point85 import point
from time85 import sha
r=Path(sys.argv[1]); group=sys.argv[2]; out=r/('native' if group=='main' else 'small')
keys=[v.split()[1] for v in (r/(group+'.txt')).read_text().splitlines()]
def one(args):
    case,mode=args
    z=out/case/f'v{mode}'
    expected=r/'streams'/case/f'v{mode}.bin'
    if z.exists():
        try:
            rec=json.loads((z/'run.json').read_text())
            assert rec['rec']==sha(z/'verify.yuv')==sha(z/'rec.yuv')
            assert rec['stream']==sha(z/'stream.bin')==sha(expected)
            assert 'Total Time:' in (z/'encode.log').read_text() and '(OK)' in (z/'decode.log').read_text()
        except (OSError,AssertionError,ValueError,KeyError):
            saved=r/'interrupted'/time.strftime('%H%M%S')/case/f'v{mode}';saved.parent.mkdir(exist_ok=True,parents=True)
            shutil.move(z,saved)
    point(out,Path('.'),r/'CP1',case,mode,'CP1',default=mode==7)
    for f in z.iterdir():
        if f.is_file():
            with f.open('rb') as fp:os.fsync(fp.fileno())
    assert sha(z/'stream.bin')==sha(expected),(case,mode)
    print(time.asctime(),'REPLAY MATCH',case,mode,flush=True)
jobs=[(name,mode) for name in sorted(keys,key=lambda z:-int(z.split('_q')[1])) for mode in (7,8)]
with cf.ThreadPoolExecutor(int(sys.argv[3]))as pool:
    list(pool.map(one,jobs))
