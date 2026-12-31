from eleven import *
def gen():
 f=(lab10/'flat10.hpp').read_text()
 f=f.replace(' int correction=0,stage=0;',' int correction=0,stage=0;int ablation=0;__m256i split{},xvec{},dvec{};')
 f=f.replace('auto p=_mm256_madd_epi16(x,d);','auto p=_mm256_madd_epi16(x,d);split=p;xvec=x;dvec=d;')
 f=f.replace('  int act=filter.read','  if(ablation&1)last.step=tick;\n  int act=filter.read')
 f=f.replace('  return row=code3','  if(ablation&2)act=0;\n  return row=code3')
 f=f.replace('hist.finish(row,y);fix3::observe(bank.target(role),last,row,y);','hist.finish(row,y);if(!(ablation&1))fix3::observe(bank.target(role),last,row,y);')
 f=f.replace('int inc=(t==37||t==38)?0:', 'int inc=(t==37||t==38||(this->ablation&8))?0:')
 f=f.replace('if(e.role!=37){','if(e.role!=37&&!(this->ablation&4)){')
 put(lab11/'basis11.hpp',f)
if __name__=='__main__':gen()

