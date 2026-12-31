from six import *
prev=root/'path5/lab'
def make():
 v=(prev/'switch.hpp').read_text()
 v=v[:v.index('struct NodeEvent')]+'''struct NodeEvent:Atom{
 uint32_t where=0;
 uint8_t ref=0;
 inline void source(const Event&e,const Side&s,const Event*before,const Side*prior,int pos){
  set(e,s);if(pass()||kind!=1)return;
  int k=s.val[12];
  if(!k)return;
  assert(before);
  assert(pos>=k-1&&before[-(k-1)].role==13);
  if(prior[-(k-1)].val[13]){ref=7;return;}
  assert(pos>=k&&before[-k].role==31&&before[-k].y==1&&before[-k].seq==e.seq);
  auto&q=before[-k];ref=q.role==31&&q.seq==e.seq&&q.y?uint8_t(min(6,int(q.r)/72)):7;
 }
 inline bool stop(int variant)const{
  if(kind!=1||variant==0||variant==4)return true;
  if((variant==2||variant==5)&&group==31)return true;
  return !y||(key[11]&7)==7;
 }
 inline int idx(int i,int code)const{
  if(code>=3&&kind==1&&i==11&&(key[11]&7))return in(11)-key[11]+8*ref+(key[11]&7);
  return in(i);
 }
};
''' + v[v.index('inline vector<node5::Hint>'):]
 v=v[:v.index('inline Switch rules')]+'''inline Switch rules(int mode,int kind){
  return kind==0?Switch{1,1,0,0}:Switch{0,0,.125f,0};
}
'''+v[v.index('inline float polarity'):]
 v=v.replace('x[v.in(i)]','x[v.idx(i,variant)]').replace('push(e.in(i),key)','push(e.idx(i,variant),key)')
 v=v.replace('void commit(const Atom&v,Cell&c){','void commit(const NodeEvent&v,Cell&c){\\n  if(!v.stop(variant))return;'.replace('\\n','\n'))
 v=v.replace('  Vec key,dir,gate,val,d1,d2;', '''  Vec key,dir,gate,val,d1,d2;
  if(!e.stop(variant)){
   for(int j=0;j<H;j++){
    key.z[j]=c.err*c.dir.z[j];dir.z[j]=c.err*c.ctx.z[j];adj.z[j]+=key.z[j];
    residue.z[j]+=.125f*polarity(j)*dir.z[j];
   }
   for(int i=0;i<F;i++)push(e.idx(i,variant),key);
   for(int i=0;i<4;i++)push(baseRead+e.out(i),dir);
   return;
  }''')
 v=v.replace('path5/work/','path6/work/')
 put(srcdir/'fold.hpp',v)
 for m in ['train','score']:
  a=(prev/('gate'+m+'.cpp')).read_text().replace('switch.hpp','fold.hpp').replace('"H"+','"J"+').replace('path5/','path6/').replace('tables/H','tables/J')
  a=a.replace('f.set(z[i],w[i]);','f.source(z[i],w[i],&z[i],&w[i],i);').replace('v[i].set(a[i],x[i]);','v[i].source(a[i],x[i],&a[i],&x[i],i);')
  put(srcdir/('fold'+m+'.cpp'),a)
 put(srcdir/'view.py',(prev/'nodeview.py').read_text().replace('from five','from six'))
if __name__=='__main__':make();compile6("foldtrain");compile6("foldscore")
