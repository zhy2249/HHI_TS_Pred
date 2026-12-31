"""Reproduce the eight LB_HIGH native points for each requested mode. Never submit jobs."""
from pathlib import Path
from point import run
import argparse
p=argparse.ArgumentParser()
p.add_argument('root',type=Path);p.add_argument('build',type=Path)
p.add_argument('modes',nargs='+',type=int,choices=range(5))
a=p.parse_args()
for title,start in [('RaceHorsesC',160),('FourPeople',448)]:
    for q in [22,27,32,37]:
        for m in a.modes:run(a.root/'native',a.build/'bin/EncoderApp',title,start,3,q,m)
