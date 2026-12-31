"""Decode the new streams with an empty work directory, no event inputs."""
import argparse
from pathlib import Path
import re
import shutil
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory

from run import BLIND, INPUTS, VALIDATION, check


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--decoder',type=Path,required=True)
    args=p.parse_args()
    for name,(frames,_) in (INPUTS|VALIDATION|BLIND).items():
        root=args.out/name
        with TemporaryDirectory(prefix='e2-') as tmp:
            folder=Path(tmp)
            shutil.copy2(root/'q15-lift.bin',folder/'trial.bin')
            shutil.copy2(args.decoder,folder/'reader')
            process=run(['./reader','-b','trial.bin'],env={'PATH':'/usr/bin:/bin','GEOM_MODE':'read'},
                        cwd=folder,check=False,stdout=PIPE,stderr=STDOUT,text=True)
            check(process.returncode==0 and process.stdout.count('(OK)')==frames,'reconstruction')
        standard=(root/'decoder.log').read_text(encoding='utf-8')
        pattern=r'POC\s+(\d+).*?\[MD5:([^\]]+)\]'
        check(re.findall(pattern,standard)==re.findall(pattern,process.stdout),'hash list mismatch')
        print(name,frames,'OK',flush=True)


if __name__=='__main__':
    main()
