// Sum the exact four-row maximum on the whole space of 24^4 lookup tables.
// Prices are finite nonnegative weighted savings. Each entry uses the same table.
#include <algorithm>
#include <array>
#include <cmath>
using namespace std;
constexpr int P=24, N=P*P;
extern "C" void allTables(int n,const double*a,double*out){
 fill(out,out+N*N,0.);
 double u[N],v[N],base=0.;
 for(int j=0;j<n;j++,a+=4*P){
  const double lower=max(max(*min_element(a,a+P),*min_element(a+P,a+2*P)),
                         max(*min_element(a+2*P,a+3*P),*min_element(a+3*P,a+4*P)));
  const double high=*max_element(a,a+4*P);
  base+=lower;if(high==lower)continue;
  for(int k=0;k<N;k++){
   u[k]=max(0.,max(a[k/P],a[P+k%P])-lower);
   v[k]=max(0.,max(a[2*P+k/P],a[3*P+k%P])-lower);
  }
  for(int k=0;k<N;k++){
   double*row=out+k*N;const double y=u[k];
   for(int l=0;l<N;l++)row[l]+=max(y,v[l]);
  }
 }
 for(int i=0;i<N*N;i++)out[i]+=base;
}
