from dev import *
from observer import compile_src,link
def rank(x):
 x=x.replace('else if (p->m_poc != first->m_poc && (!next[side] || distance(p) < distance(next[side])))','else if (!next[side] && p->m_poc != first->m_poc)')
 x=x.replace('  // Prefer a bracket.', '''  // When opposite references are missing, retain a companion in
  // list order. A new nearest reference displaces the previous one.
  // Prefer a bracket.''')
 return x
if __name__=='__main__':
 for m in (1,3):
    repo=R/('old'+str(m));wd=R/'probe'/repo.name
    p=wd/'Rank.cpp';put(p,rank((wd/'ContextModelling.cpp').read_text()))
    compile_src(repo,p,'CommonLib',wd/'Rank.o')
    for typ,obj in [('RankGeo',wd/f'pilot{m}geo/Contexts.o'),('Rank',wd/'Contexts.o')]:
        link(repo,'DecoderApp',[wd/'BinDecoder.o',wd/'VLCReader.o',wd/'Rank.o',obj],wd/typ)
    for k,z in cases.items():
        if z['role']=='dev':trans(repo.name,'RankGeo',k,z)
