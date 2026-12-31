"""Compare the finite-marginal cumulative divisions against unbounded integers."""
from pathlib import Path
import subprocess as sp
HERE=Path(__file__).resolve().parent


def test(out):
    wrapper=out/'ratio_test.cpp'
    wrapper.write_text('''#define main entry_unused
#include <iostream>
#undef main
''' + (HERE/'matched.cpp').read_text(encoding='utf-8').replace('int main(int argc,char**argv)', 'int adapter_entry(int argc,char**argv)')+
'''\nint main() {W n;U a,b,c,d,g;while(std::cin>>n>>a>>b>>c>>d>>g)
    std::cout<<ratio(n,a,b,c,d,g)<<"\\n";}\n''',encoding='utf-8')
    sp.run(['g++','-std=c++17','-O2','-I',HERE,wrapper,'-o',out/'ratio_test'],check=True)
    cases=[]
    for g in (*range(0,69),120,255,400):
        for top in (1<<32,1<<40):
            for c,d in ((1<<24,1<<24),((1<<25)-1, 1<<24),(24242345,17321700)):
                for a in (0,1,c//2,c-1,c):
                    for b in (0,1,d//2,d-1,d):
                        for n in (top//4+1,top-512,top-2):
                            cases.append((n,a,b,c,d,g))
    result=sp.run([out/'ratio_test'],input=''.join(' '.join(map(str,x))+'\n' for x in cases),
                  capture_output=True,text=True,check=True)
    for (n,a,b,c,d,g),actual in zip(cases,result.stdout.splitlines(),strict=True):
        expected=n*((a<<g)+b)//((c<<g)+d)
        if int(actual)!=expected:
            raise AssertionError((n,a,b,c,d,g,expected,actual))
    print('joint CDF ratios',len(cases))
