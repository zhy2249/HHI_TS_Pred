from thirty import *
def emit():
 x=(lab30/'score30.cpp').read_text().replace('delta30.hpp','flex30.hpp')
 x=x.replace('int mask,version;', 'int mask,version,news;int8_t extra[37][3][8];')
 x=x.replace('mask=version=0','mask=version=news=0').replace('"M%dd%de%d",&mask,&version,&epoch)==3','"G%dr%dm%de%d",&version,&news,&mask,&epoch)==4')
 x=x.replace('  if(name=="Start")assert',r'''  for(int j=0;j<37;j++)for(int k=0;k<8;k++){
   extra[j][0][k]=clip30(lrint(mat.ext[j].u[k]*64./M_LN2));
   extra[j][1][k]=clip30(lrint(mat.ext[j].sum[k]*64./M_LN2));
   extra[j][2][k]=clip30(lrint(mat.ext[j].gate[k]*64.));
  }
  if(name=="Start")assert''')
 x=x.replace('  auto result=_mm_add_epi32(_mm_madd_epi16(x,w),_mm_madd_epi16(z,decode(r.w)));',r'''  auto bias=decode(r.w);
  if(b.news&1)bias=_mm_add_epi16(bias,_mm_mulhrs_epi16(decode(b.extra[t.role][0]),_mm_set1_epi16(256*((t.u>>1)-128))));
  if(b.news&2)bias=_mm_add_epi16(bias,_mm_mulhrs_epi16(_mm_slli_epi16(decode(b.extra[t.role][1]),2),_mm_set1_epi16(t.s*128)));
  auto result=_mm_add_epi32(_mm_madd_epi16(x,w),_mm_madd_epi16(z,bias));''')
 a=x.index('  if(b.version==1)h=');b=x.index('  h=_mm_add_epi16(h,_mm_add_epi16(impulse',a)
 x=x[:a]+r'''  if(b.version==1||b.version==2)h=_mm_sub_epi16(_mm_mulhrs_epi16(decay,before),delta);
  else h=_mm_mulhrs_epi16(decay,h);
  if(b.version==0||b.version==2){
   auto v=decode(b.version==0?b.gate[i]:b.extra[t.role][2]);
   auto proj=_mm_mulhrs_epi16(_mm_slli_epi16(delta,2),_mm_slli_epi16(v,7));
   h=_mm_add_epi16(h,proj);
  }
'''+x[b:]
 x=x.replace('  float est=',r'''  auto rr=_mm256_load_ps(f.read);
  if(b.news&1)rr=_mm256_fmadd_ps(_mm256_load_ps(b.mat.ext[t.role].u),_mm256_set1_ps(((t.u>>1)-128)/128.f),rr);
  if(b.news&2)rr=_mm256_fmadd_ps(_mm256_load_ps(b.mat.ext[t.role].sum),_mm256_set1_ps(t.s/64.f),rr);
  float est=''').replace('_mm256_mul_ps(zf,_mm256_load_ps(f.read))','_mm256_mul_ps(zf,rr)')
 a=x.index('  if(b.version==1)hf=');b=x.index('  hf=_mm256_min_ps',a)
 x=x[:a]+r'''  if(b.version==0)hf=_mm256_fmadd_ps(a,hf,_mm256_fmadd_ps(xf,_mm256_load_ps(f.gate),common));
  if(b.version==1)hf=_mm256_sub_ps(_mm256_fmadd_ps(a,zf,common),xf);
  if(b.version==2)hf=_mm256_fmadd_ps(_mm256_load_ps(b.mat.ext[t.role].gate),xf,_mm256_sub_ps(_mm256_fmadd_ps(a,zf,common),xf));
  if(b.version==3)hf=_mm256_fmadd_ps(a,hf,common);
'''+x[b:]
 # Limit narrow-lane trials to at most eight active banks when scaling observations by 8.
 x=x.replace('OPTION(255);default:', 'OPTION(255);OPTION(1023);default:')
 x=x.replace('for(int i=2;i<argc;i++)b.emplace_back().init(argv[i],64);','for(int i=3;i<argc;i++){int d=stoi(argv[2]);assert(d>=128||string(argv[i]).find("m1023")==string::npos);b.emplace_back().init(argv[i],d);}')
 put(lab30/'flexscore30.cpp',x)
if __name__=='__main__':emit()
