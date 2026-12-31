from sixteen import *
def gen():
 s=(lab16/'extended16.cpp').read_text()
 s=s.replace('void test(const Batch&','template<bool Small>void test(const Batch&').replace(' Small15 p;', ' Arc<Small> p;').replace('const Small15&u','const auto&u')
 s=s.replace(' double fees[38]',' double fees[38]').replace('auto h=d.visit','''long long actual=0;int before=-1;
 struct Raw0{unsigned v=510;long long n=0;
  void push(int q,int y){
   if(q==512){n++;return;}
   unsigned a=1+((v*min(q,511-q))>>9),k;
   if(y==(q>>8)){v-=a;k=v<256;}
   else{v=a;k=min(6u,8u-(31-__builtin_clz(v)));}
   v<<=k;n+=k;
   assert(v>=64&&v<=510);
  }
  long long count()const{return (n+7+9)/8*8;}
 } st;
 auto h=d.visit''')
 s=s.replace('double v=price[q][y];','''if(e.seq!=before){if(before>=0)actual+=st.count();st=Raw0{};before=e.seq;}
  st.push(q,y);double v=price[q][y];''')
 s=s.replace("out<<d.m.id<<','<<key.name","out<<d.m.id<<','<<(Small?384:512)<<','<<actual+st.count()<<','<<key.name").replace('i,model,n,changed','i,engine,payload,model,n,changed')
 s=s.replace('for(auto&key:m)for(int n:{0,68,69,70,71,79,87,215,343,471})test(d,t,key,n,z);','''for(auto&key:m){
   for(int n:{71,79,343}){
    test<true>(d,t,key,n,z);test<false>(d,t,key,n,z);
   }
   if(key.name=="ref"){test<true>(d,t,key,0,z);test<false>(d,t,key,0,z);}
  }''')
 put(lab16/'actual16.cpp',s)
def score(tag):
 a=tab16(tag);refs={(v['i'],v['engine']):v for v in a if v['model']=='ref_0'}
 if len(refs)==0:refs={(v['i'],v['engine']):v for v in tab16('trial')if v['model']=='ref_0'}
 base={(z['i'],z['label'][3:]):z for z in tab15('verified_select')}
 assert refs.keys()==base.keys()and len(base)==50
 out=[]
 for v in a:
  i=v['i'];k=(i,v['engine']);r=refs[k];assert base[k]['digest']==r['digest'];q=co[i]
  def d(t):return 100.*(float(r[t])-float(v[t]))/int(q['bits'])
  out.append(dict(i=i,seq=q['seq'],cfg=q['cfg'],qp=q['qp'],engine=v['engine'],model=v['model'],gain=d('bits'),integer=d('payload'),ep=d('ep')))
 f=['gain','integer','ep'];p=['engine','model'];res=report(out,f,p)
 clips=report(out,f,p+['seq'])
 for r in res:
  a1=[q['integer']for q in clips if all(q[t]==r[t]for t in p+['cfg'])]
  assert len(a1)==4
  r.update(low=min(a1),high=max(a1),wins=sum(z>0 for z in a1))
 for k,y in by(res,lambda r:r['model']).items():
  print(k,*[round(r[t],5)for t in ['integer','gain']for r in y])
 save16(tag+'_points',out);save16(tag+'_score',res);save16(tag+'_clips',clips)
if __name__=='__main__':gen()if len(sys.argv)==1 else score(sys.argv[1])
