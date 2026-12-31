from eleven import *
def patch(s,a,b,n=1):
 assert s.count(a)==n,(a,s.count(a));return s.replace(a,b)
def gen():
 (work11/'teacher').mkdir(exist_ok=True)
 h=(lab10/'prior10.hpp').read_text().replace('path10/work/fresh','path11/work/teacher')
 h=patch(h,'uint8_t ref=0;uint16_t raw=512;', 'uint8_t ref=0;uint16_t raw=512;float residual=0;')
 h=patch(h,'int it=0;float penalty=1.f;','int it=0;float penalty=1.f;float alpha=0;')
 h=patch(h,'penalty=k==0?1.f:k==1?.5f:1.f;','penalty=1.f;alpha=k==1?1.f:k==2?.5f:k==3?-.5f:0;')
 h=patch(h,'expf(-clamp(prior[v.r]+d,-12.f,12.f))','expf(-clamp(prior[v.r]+d+alpha*v.residual,-12.f,12.f))')
 put(lab11/'teacher11.hpp',h)
 s=(lab10/'fresh10.cpp').read_text().replace('path10/work/fresh','path11/work/teacher').replace('path10/tables/Btrain','path11/tables/Strain').replace('prior10.hpp','teacher11.hpp')
 s=patch(s,'   Input z(m);',r'''   vector<int16_t>shadow(m.n+m.ep);
   {
    ifstream ff("path11/work/"+to_string(m.id)+".rec",ios::binary);assert(ff);
    struct H{uint16_t q,b;int8_t local,adj,path,edge;};static_assert(sizeof(H)==8);
    vector<H>buf(65536);for(size_t off=0;off<shadow.size();){
     size_t n=min(shadow.size()-off,buf.size());ff.read((char*)buf.data(),n*sizeof(H));assert(ff);
     for(size_t p=0;p<n;p++){
      auto&u=buf[p];shadow[off+p]=int16_t(u.q+1024*0);
      // s = logit of deployed response less logit of frozen single-vector row
     }
     off+=n;
    }
    assert(ff.peek()==EOF);
   }
   Input z(m);'''.replace('vector<int16_t>shadow','vector<float>shadow').replace('int16_t(u.q+1024*0)','prior[u.q]-float(u.local)*(float(M_LN2)/16.f)'))
 s=patch(s,'     if(f.pass())','     f.residual=clamp(shadow[i]-prior[f.r],-1.5f,1.5f);\n     if(f.pass())')
 put(lab11/'learn11.cpp',s)
 s=(lab10/'cast10f.cpp').read_text().replace('path10/work/fresh','path11/work/teacher')
 put(lab11/'cast11.cpp',s)
 s=(lab10/'compare10f.cpp').read_text().replace('path10/tables/fresh_','path11/tables/sc_')
 s=patch(s,'string(k<0?"path9":"path10")+"/work/"+(k<0?"":"fresh/")','string(k<0?"path9/work/":"path11/work/teacher/")')
 s=patch(s,'struct Charge10{uint16_t q[2];};','struct Charge10{uint16_t q[2],x[2];};')
 s=patch(s,'get7<Charge10>("path10/work/"+to_string(m.id)+".q"','get7<Charge10>("path11/work/"+to_string(m.id)+".rec"')
 s=s.replace('charges[i].q[1]','charges[i].q[2]').replace('charges[i].q[0]','charges[i].q[1]').replace('charges[i].q[2]','charges[i].q[0]').replace('tiny','mid')
 put(lab11/'compare11.cpp',s)
if __name__=='__main__':gen()
