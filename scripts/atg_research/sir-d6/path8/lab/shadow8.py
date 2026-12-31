from eight import *
def sub(z,*edits):
 for a,b in edits:
  assert a in z,a
  z=z.replace(a,b)
 return z
def gen():
 h=(L5/'context_hook.hpp').read_text()
 h=h.replace("nlanes=6","nlanes=9").replace("updateC8","update8")
 h=h[:h.index('constexpr int gf')]+'''constexpr int gf[nlanes]={0,0,0,0,4,1,0,1,0};
constexpr int gs[nlanes]={0,0,4,4,4,1,2,4,-4};
'''+h[h.index("inline int delta"):]
 h=h.replace('if(i)p.setState','if(i>1)p.setState')
 put(lab8/'context_hook.hpp',h)
 z=(L5/'context_eval.cpp').read_text()
 z=sub(z,('"intgate.hpp"','"fusion7.hpp"'),("nlanes=6","nlanes=9"),('node5::Node<false,2> model;','edge7::Fusion<2,0,true,false,true> model;\n int adjusted=0,pre=0,rawMove[38]{},midMove[38]{};double first[38]{};'),('SIR5_','SIR8_'),('updateC8','update8'),('lane.model.strength=3;lane.model.load("path5/work");','lane.model.load(".",2048);'),('raw,host,hash','raw,host,hash,u_change,m_change,initial'),("<<v.rows<<","<<v.rows<<','<<v.rawMove[c]<<','<<v.midMove[c]<<','<<v.first[c]<<"),('  e.y=0;e.u=u;e.r=v;', '''  int old=e.u,mid=e.r;
  e.y=0;e.u=u;e.r=v;'''),('  auto t=e.role;','''  if(e.role!=37&&k!=0&&k!=3&&k!=5){
   q=w.model.row;w.model.record=q;
  }
  auto t=e.role;w.adjusted=q;w.pre=w.model.row;
  w.rawMove[t]+=u!=unsigned(old);w.midMove[t]+=v!=unsigned(mid);
  if(!e.seq)w.first[t]+=price[q][truth];'''),('q!=paths[0].model.row','q!=paths[0].adjusted'))
 put(lab8/'context_eval.cpp',z)
 z=(L5/'try_ctx.py').read_text()
 z=sub(z,("from five import *\nfrom node5 import lib,bd,sources",'''from eight import *
srcdir=lab8;wk=work8;export=save8
hh=p/'e10-q2/HHI';lib=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source'
sources={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
'''),("'-I'+str(lab),'-I'+str(root/'path4/lab')","'-I'+str(lab),'-I'+str(src7),'-I'+str(srcdir6),'-I'+str(L5),'-I'+str(root/'path4/lab')"),("srcdir=lab8;","srcdir6=srcdir;srcdir=lab8;"),("SIR5_","SIR8_"),("len(a)==228 and len(records)==6","len(a)==342 and len(records)==9"))
 z=z[:z.index(' ref,=')]+''' ref,=[r for r in tab7('ptfusion') if r['model']=='one'and r['i']==id]
 assert all(y['hash']==ref['digest']for y in a if y['lane']=='0')
 assert abs(sum(float(y['bits'])for y in a if y['lane']=='0')-float(ref['cost']))<.0001
 ref={'events':ref['n']}
'''+z[z.index(' mark=dict'):]
 z=z.replace(" elif sys.argv[1]=='check':",""" elif sys.argv[1]=='check':
  assert set(picks())=={x['i']for x in read(root/'path5/tables/context_sources.csv')}""")
 put(lab8/'context8.py',z)
if __name__=='__main__':gen()
