"""Build the standalone code. --hhi also links against an existing HHI release build."""
import argparse
from pathlib import Path
import subprocess
import sys

from build_probe import HERE, ROOT, build


def run(args):
    result=subprocess.run(args,check=False)
    if result.returncode:
        raise SystemExit(result.returncode)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--compiler',default='g++')
    parser.add_argument('--lean',action='store_true')
    parser.add_argument('--sanitize',action='store_true')
    parser.add_argument('--hhi',action='store_true')
    parser.add_argument('--base',type=Path,default=ROOT/'build/retrained-cabac-20261211-verified/current')
    args=parser.parse_args()
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for name in ['test_core','ternary','joint','encode','cost','example']:
        flags=['-std=c++17','-Wall','-Wextra','-Werror','-O3']
        target=name
        if name=='joint':
            flags+=['-shared','-fPIC']
            target='joint.so'
        if args.sanitize and name=='test_core':
            flags+=['-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all',
                    '-fno-omit-frame-pointer','-no-pie']
        run([args.compiler,*flags,HERE/(name+'.cpp'),'-o',out/target])
    run([sys.executable,'-B',HERE/'test_fibers.py'])
    run([out/'test_core'])
    run([out/'ternary'])
    run([out/'example'])
    if args.lean:
        run(['lean',HERE/'Transfer.lean'])
    if args.hhi:
        build(args.base.resolve(),out)


if __name__=='__main__':
    main()
