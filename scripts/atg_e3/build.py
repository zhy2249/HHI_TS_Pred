"""Build V1 to V3, optional specialization, and standalone tests."""
import argparse
import hashlib
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import fast
import test_ratios

HERE=Path(__file__).resolve().parent
FLAGS=['-std=c++17','-Wall','-Wextra','-Werror','-O3','-march=native']


def run(*cmd):
    return sp.run(list(map(str,cmd)),check=True)


def demo(out):
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        t=Path(tmp)
        # Include saturated values, a moving edge and a constant plane.
        seq=bytearray()
        for i in range(5):
            for w,h in [(32,24),(16,12),(16,12)]:
                seq.extend(bytes(0 if x<2*i else ((x+y*2+i*7)%8)*31 for y in range(h) for x in range(w)))
        (t/'in.yuv').write_bytes(seq)
        for q in (22,27,32,37):
            outputs={}
            for m in ('apair','ameet','aluma','ffreeze','freplay','fpair','fluma','fmeet'):
                def quiet(*cmd):
                    sp.run(list(map(str,cmd)),check=True,stdout=sp.DEVNULL)
                quiet(out/'v3','encode',m,32,24,25,5,q,t/'in.yuv',t/'stream',t/'enc')
                quiet(out/'fast/fast','decode','-b',t/'stream',t/'dec')
                outputs[m]=(t/'dec').read_bytes()
                if (t/'enc').read_bytes()!=outputs[m] or len(outputs[m])!=len(seq):
                    raise ValueError('fast decoder')
                quiet(out/'fast/fast','encode',m,32,24,25,5,q,t/'in.yuv',t/'opt',t/'opt.yuv')
                if (t/'stream').read_bytes()!=(t/'opt').read_bytes():raise ValueError('bit mismatch')
            if outputs['ffreeze']!=outputs['aluma'] or outputs['freplay']!=outputs['ameet']:
                raise ValueError('frozen replay')
            for p in (32,40):
                quiet(out/'v3','encode','ffreeze',32,24,25,5,q,t/'in.yuv',t/'stream',t/'enc')
                quiet(out/'match','encode',p,t/'stream',t/'mx')
                quiet(out/'match','decode',p,t/'mx',t/'rx')
                if (t/'rx').read_bytes()!=outputs['aluma']:raise ValueError('finite law')
        print('32 synthetic points and 8 direct marginal controls passed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--lean',action='store_true')
    parser.add_argument('--sanitize',action='store_true')
    a=parser.parse_args()
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for version in ('v1','v2','v3','match'):
        src=HERE/('matched.cpp' if version=='match' else 'video.cpp')
        if version in ('v1','v2'):src=HERE/'history'/version/'video.cpp'
        run('g++',*FLAGS,src,'-o',out/version)
        print(version,hashlib.sha256((out/version).read_bytes()).hexdigest(),flush=True)
    fast.build(out/'fast')
    san=['-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-no-pie'] if a.sanitize else []
    run('g++',*FLAGS,*san,HERE/'test_solver.cpp','-o',out/'test_solver')
    run(out/'test_solver')
    run(sys.executable,'-B',HERE/'test_math.py')
    if a.lean:run('lean',HERE/'Quotient.lean')
    test_ratios.test(out)
    demo(out)

if __name__=='__main__':
    main()
