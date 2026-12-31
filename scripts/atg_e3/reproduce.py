"""Explicit research catalog runner. Only the user-selected stages execute."""
from pathlib import Path
import argparse
import subprocess
import sys
from analyze import catalog


def run(*cmd):
    subprocess.run(list(map(str,cmd)),check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=Path,required=True)
    parser.add_argument('--videos',type=Path,default=Path.home()/'videos')
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--stages',choices=['discovery','revision','continuous','main','matched','audit','tables'],
                        nargs='+',required=True)
    p=parser.parse_args()
    here=Path(__file__).resolve().parent
    root=p.runs.resolve()
    recordings=catalog()
    for stage in p.stages:
        if stage in recordings:
            exe,_,scope=recordings[stage]
            for seq,modes in scope.items():
                run(sys.executable,'-B',here/'run.py','--exe',root/exe,'--out',root/stage,
                    '--seq',seq,'--profiles',*modes.split(),'--jobs',p.jobs,'--videos',p.videos)
        if stage=='matched':
            run(sys.executable,'-B',here/'matched.py','--exe',root/'match','--runs',root,'--jobs',p.jobs)
        if stage=='audit':
            run(sys.executable,'-B',here/'audit_video.py','--reader',root/'fast/fast','--runs',root,
                '--jobs',p.jobs,'--videos',p.videos)
        if stage=='tables':
            run(sys.executable,'-B',here/'analyze.py','--runs',root,'--out',root/'tables','--videos',p.videos)
if __name__=='__main__':
    main()
