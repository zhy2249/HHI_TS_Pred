"""Freeze two physically motivated ablations before reading the new B four-point data."""
from combine import *
from time import asctime
kernel='''// Finite support, QP and motion relative features. Slot 44..51 and 57..61 are free only in S3.
template<class U> inline void projectScale(U *p)
{
  if (!p[32]) return;
  unsigned a=p[36]-(p[1]?32u-__builtin_clz(unsigned(p[1])):0u);
  unsigned spread=p[72], motion=p[68];
  p[44]=p[32]+3*a;
  p[45]=p[33]+3*a;
  p[46]=p[34]+3*a;
  p[47]=p[35]+3*a;
  p[48]=p[33]+6*spread;
  p[49]=p[33]+6*motion;
  p[50]=p[34]+256-int(p[33])-6*int(spread);
  p[51]=p[35]+256-int(p[33])-6*int(motion);
  p[57]=64+p[70]-p[71];
  p[58]=64+motion-spread;
  p[59]=p[32]+6*spread;
  p[60]=p[34]+6*spread;
  p[61]=p[34]+256-int(p[35]);
}
'''
def generate():
    (t/'scale3.hpp').write_text('#pragma once\n'+kernel)
    s=(t/'temp.cpp').read_text().replace('const [[maybe_unused]] unsigned period=', '[[maybe_unused]] const unsigned period=')
    s='#include "scale3.hpp"\n'+s
    s=s.replace('dst=root+"/temporal"', 'dst=root+"/scale"+string(argv[2])')
    s=s.replace('vector<Feature> features;', 'vector<Feature> features;\n const bool enhance=dst.back()==\'B\';')
    s=s.replace('if(j==12||j==74)continue;', 'if(j==12||j==74||(!enhance&&((j>=279&&j<=286)||(j>=292&&j<=296))))continue;')
    s=s.replace('    unsigned cursor=0;', '''    if(enhance) for(auto &p:seq){
        fill_n(p.vec+44,8,0);
        fill_n(p.vec+57,5,0);
        projectScale(p.vec);
    }
    unsigned cursor=0;''')
    assert 'if(enhance)'in s and 'root+"/scale"'in s
    (t/'learn3.cpp').write_text(s)
    compile_it('learn3')
def compile_it(name):
    subprocess.run(['g++','-O3','-std=gnu++17','-fopenmp','-I'+str(w/'scripts/atg_e85'),'-I'+str(w/'source/Lib/CommonLib'),t/(name+'.cpp'),'-o',r/name],check=True)
if __name__=='__main__':
    generate()
    for level in ['A','B']:
        print(asctime(),level,flush=True)
        subprocess.run([r/'learn3',r,level],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
        assert len(list((r/('scale'+level)).glob('*.fit')))==18
        subprocess.run(['sync','-f',r],check=True)
    print(asctime(),'finished',flush=True)
