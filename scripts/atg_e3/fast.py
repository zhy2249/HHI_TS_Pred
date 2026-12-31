"""Generate an optional byte-equivalent specialization without changing the frozen experiment."""
from pathlib import Path
import argparse
import subprocess
import shutil

HERE=Path(__file__).resolve().parent


def edit(src,old,new):
    if src.count(old)!=1:
        raise ValueError('source differs: '+old)
    return src.replace(old,new)


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    for f in ('image.hpp','video.cpp'):
        shutil.copyfile(HERE/f,out/f)
    s=(HERE/'coder.hpp').read_text()
    s=edit(s,'double normal=0;','double normal=0;\n  W reciprocal=0;')
    s=edit(s,'    normal=std::log2','    reciprocal=(~W(0))/cum[N]+1;\n    normal=std::log2')
    s=edit(s,'    return U(j+Wide(range-N)*cdf(j)/denom());','''    if(!a||!b||!offset){
      W m=!a?t.mass(offset,j):t.cum[j];
      W x=(range-N)*m;
      W q=W((Wide(x)*t.reciprocal)>>64);
      return U(j+q-(q*t.cum[N]>x));
    }
    return U(j+Wide(range-N)*cdf(j)/denom());''')
    s=edit(s,'    int lo=0,hi=N;', '''    if(!a||!b||!offset){
      int i=(!a?offset:0)&Mask;
      U start=i?edge(range,i):0;
      if(r>=start && (i==N-1||r<edge(range,i+1)))return i;
    }
    int lo=0,hi=N;''')
    (out/'coder.hpp').write_text(s)
    s=(HERE/'fibre.inc').read_text()
    s=edit(s,'int d,U D,Plan& p) {','int d,U D,Plan& p,bool quick=false,int readH=0,U readV=0) {')
    s=edit(s,'''    int u=p.which;
    walk(m,x.y,u,p.route[u]);
    p.depth=p.route[u].h;
    if(p.merge){''','''    // |d| >= 68 certifies that the other leg has zero capacity.
    const bool skip=quick && p.merge && std::abs(d)>=68;
    if(skip)p.which=d<0;
    int u=p.which;
    if(readH){
      check(u==x.path,"inadmissible long route");
      p.route[u].h=readH;
      p.route[u].vol=readV;
    }else walk(m,x.y,u,p.route[u]);
    p.depth=p.route[u].h;
    if(skip){
      p.route[1-u].h=p.depth+B+1;
    }else if(p.merge){''')
    s=edit(s,'    make(m,r,x,d,D,p);\n    return p.price();','    make(m,r,x,d,D,p,true);\n    return p.price();')
    s=edit(s,'      U z=read(B),v=1u<<B;','      W begin=pos;\n      U z=read(B),v=1u<<B;')
    s=edit(s,'      make(m,r,a,d,D,p);','      make(m,r,a,d,D,p,true,int(pos-begin),v);')
    (out/'fibre.inc').write_text(s)
    s=(HERE/'decision.hpp').read_text()
    s=edit(s,'  int generated=0;', '''  int generated=0;
  int used=0;
  V seen[4];''')
    s=edit(s,'    generated++;\n    int d=','''    generated++;
    for(int j=0;j<used;++j)if(z.y==seen[j])return;
    if(used<4)seen[used++]=z.y;
    int d=''')
    (out/'decision.hpp').write_text(s)
    subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror','-march=native',out/'video.cpp','-o',out/'fast'],check=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    build(p.parse_args().out)
