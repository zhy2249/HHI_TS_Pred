"""Retain the existing causal intra calibration, and fit a small residual in the actual row alphabet."""
from compact14 import *
def train_residual():
    s=(t/'learn14.cpp').read_text()
    s=s.replace('const bool anchored=level<2;','const bool anchored=false;').replace('data.push_back({int(x[1]),float(soft),seed});','data.push_back({int(q),float(soft),seed});')
    s=s.replace('for(int id:{1,2,4,5,','for(int id:{0,1,2,3,4,5,')
    s=s.replace('std::string("ABCD")','std::string("A")').replace('root+"/compact14"','root+"/residual14"')
    assert 'int(q),float(soft)'in s and 'root+"/residual14"'in s
    (t/'learn14c.cpp').write_text(s)
    compile_it('learn14c')
    subprocess.run([r/'learn14c',r],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    for k in (12,13):
        rows=(r/'residual14A'/f'{k}.fit').read_text().splitlines()
        print(k,len(rows))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':train_residual()
