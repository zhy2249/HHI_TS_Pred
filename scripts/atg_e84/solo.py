"""Generate the single-path diagnostic header in an isolated, restored J1 tree.
It retains the J1 log message, so identify the executable via its SHA256.
For the main live-switch deployment use the delivered F2 decoder instead.
"""
from pathlib import Path
from inverse import invert
import tempfile,hashlib,shutil,sys
here=Path(__file__).resolve().parent
dst=Path(sys.argv[1])
if dst.exists():raise ValueError("choose a new file")
with tempfile.TemporaryDirectory() as temp:
    folder=Path(temp)
    (folder/'micro/fit').mkdir(parents=True)
    shutil.copyfile(here/'fit_counts.csv',folder/'micro/fit/paths.csv')
    header=invert(folder,'nixBZ')/'Atg83Direct.h'
    shutil.copyfile(header,dst)
    print('single-path',hashlib.sha256(dst.read_bytes()).hexdigest())
