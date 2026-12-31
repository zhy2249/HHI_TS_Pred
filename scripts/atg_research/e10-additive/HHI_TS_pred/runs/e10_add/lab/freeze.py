from pathlib import Path as P
s=P('lab/direct_model.py').read_text().replace("    if compact:\n      levels","    if tag=='packed':\n      levels")
s=s.replace(' rows=[];cases=[];mask=[]',' rows=[];wide=[];cases=[];mask=[]\n profile=set(map(int,(cdir/variant/"direct").read_text().split()))')
s=s.replace("project(g,blocks,rows,'base')","project(g,blocks,wide if g in profile else rows,'direct' if g in profile else 'packed')")
s=s.replace('d%d += joint[%d]', 'd%d += fullScore[%d]')
s=s.replace(" if compact:\n    body+=",''' body+='// Dense syntax families read signed bytes directly.\\nalignas(64) constexpr int8_t fullScore[][64] = {\\n'+'\\n'.join('  {'+','.join(map(str,row))+'},'for row in wide)+'\\n};\\n'
 print('byte tables',len(wide),'packed',len(rows))
 if compact:
    body+=''')
s=s.replace('  const bool shortPath = (a.qp != 0 && a.qp <= ', '  // Select the table budget from the slice QP tag before reading any scores.\\n  const bool shortPath = (a.qp != 0 && a.qp <= ')
# Remove the old implicit 16-bit node wrap. Only substream epoch is needed.
s=s.replace("save(lib+'Contexts.h',p+h)","""h=h.replace('uint16_t node=0,tu=0;', 'bool seenNode = false;').replace('a.clearCoeff(); a.tu=++tu;','a.clearCoeff();').replace('site,node,tu,phase','site,phase')
save(lib+'Contexts.h',p+h)
n=lib+'ContextModelling.cpp'
st=get(n)
assert st.count('a.node = ++p.node;')==1
st=st.replace('a.node = ++p.node;', 'p.seenNode = true;')
save(n,st)""").replace('!p.node &&','!p.seenNode &&')
s=s.replace('3 uses new J3-Add identifiers.', '3 B401/B421.')
s=s.replace('3 U3p deep','3 U3p deep')
s=s.replace('the only selection control','the only selection control')
s=s.replace('  // Select the table budget','  // Select the table budget')
s=s.replace('  int d0', '  int d0')
P('lab/finalmodel.py').write_text(s)
