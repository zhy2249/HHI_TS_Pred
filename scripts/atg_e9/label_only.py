from scale3 import *
import numpy as np
def learn():
    s=(t/'learn6.cpp').read_text()
    s=s.replace('dst=root+"/tagged"+string(argv[2])','dst=root+"/coarse10"')
    s=s.replace('unsigned end=dst.back()==\'B\'?106:89;', 'unsigned end=106;')
    s=s.replace('||(j>=235&&j<260)||(j>=478)||(j>=235+32&&j<235+end)','||(j>=478)||(j>=235+74&&j<235+end)')
    assert '235+74&&'in s and '/coarse10'in s
    (t/'low10.cpp').write_text(s)
    compile_it('low10')
    subprocess.run([r/'low10',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    subprocess.run(['sync','-f',r],check=True)
    assert len(list((r/'coarse10').glob('*.fit')))==18
    for f in sorted((r/'coarse10').glob('*.fit')):
        for line in f.read_text().splitlines():
            z=list(map(int,line.split()))
            for key in z[3:3+2*z[2]:2]:
                assert key<235 or 309<=key<341 or 478<=key<482,(f,key)
    print('metadata-only audit complete',flush=True)
if __name__=='__main__':learn()
