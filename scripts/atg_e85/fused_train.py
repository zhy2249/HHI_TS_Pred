# Generate the budget-constrained teacher variant without any run/age state.
from pathlib import Path
base=Path(__file__).resolve().parent
s=(base/'splitfit.cpp').read_text().replace('constexpr int W=32','constexpr int W=64')
i=s.index(' for(auto &v:words(');j=s.index(' for(unsigned i=0;i<names85.size()',i)
s=s[:i]+''' for(auto &v:words("prior fused run alt exit entered age0 age1 gap zero gt root mis mass rank phase node runClass"))skip.insert(v);
 if(method=="J")for(auto &v:words("prev prevSide swing swing4 drift pull pull2 maxGap rate window wgt fast slow second tail slot kind head"))skip.insert(v);
'''+s[j:]
s=s.replace('double b=prob(row(x.e4,d[i]));','double b=prob(row(x.r,d[i]));')
s=s.replace('vector<int> d(n),where(n);','vector<int> d(n),where(n); for(int i=0;i<n;i++)d[i]=int(z.x[id.at("fullD")][i])-48;')
s=s.replace('    if(skip.count(names85[i]))continue;', '    if(skip.count(names85[i])||names85[i]=="fullD")continue;')
i=s.index('      grow(k,"U"');j=s.index('      outputs[k]',i)
s=s[:i]+'''      grow(k,"Z",5,8,.60,false,z);
      grow(k,"X",6,8,.43,false,z);
      grow(k,"J",5,6,.57,false,z);
'''+s[j:]
s=s.replace('/binary.txt','/logits.txt')
(base/'fused.cpp').write_text(s)
