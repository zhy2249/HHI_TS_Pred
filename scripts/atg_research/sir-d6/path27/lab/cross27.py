from frame27 import *
def inputs(save=True):
 labels=['trial:5','trial:7','correct:3','correct:12','tune:9','tune:11','tune:25','tune:27','trust:3','trust:4','trust:16','trust:24']
 Ts=old()[1]
 bank=[]
 for key in labels:
  t,j=key.split(':');X=np.fromfile(work27/(t+'.i16'),'<i2').reshape(-1,384,16,5)
  bank.append(delta(X[int(j)].astype(int),Ts))
 A=np.asarray(bank,dtype='<f8')
 if save:
  with (work27/'compare.f64').open('wb')as f:f.write(A.tobytes());f.flush();os.fsync(f.fileno())
 return labels,A
def generate():
 labels,x=inputs()
 s=(lab27/'metric27.cpp').read_text();i=s.index('struct Acc {');j=s.index('struct Ring')
 s=s[:i]+'''constexpr int np=12;
struct Acc {double a[3][np]{};};
static double dx[np][ns][dim];
'''+s[j:]
 i=s.index('  for(int j=0;j<n;j++){');j=s.index(' void push',i)
 s=s[:i]+'''  double impulse[np]{},per[np]{};
  for(int j=0;j<n;j++){
   int id=keys[j],flags=mask[id];
   for(int p0=0;p0<np;p0++){
    auto x=dx[p0][id];
    auto a=vec[id];double v=0;
    for(int part=0;part<3;part++){
     if(!(flags&(1<<part)))continue;
     int pos=part==0?0:part*32-16,len=part==0?16:32;
     #pragma omp simd reduction(+:v)
     for(int c=pos;c<pos+len;c++)v+=x[c]*a[c];
    }
    impulse[p0]+=v;per[p0]+=v*v;
   }
   mask[id]=0;
  }
  for(int j=0;j<np;j++){
   dst->a[0][j]+=w*per[j];
   dst->a[1][j]+=w*impulse[j]*impulse[j];
   dst->a[2][j]+=e*impulse[j];
  }
 }
'''+s[j:]
 s=s.replace('auto bank=make_unique<Acc[]>(ns*2);','auto bank=make_unique<Acc[]>(list.size());')
 s=s.replace('bank.get()+ns*omp_get_thread_num()','bank.get()+i')
 i=s.index('  ostringstream text;');j=s.index('int main()')
 s=s[:i]+r'''  ostringstream text;text<<setprecision(17);
  for(int j=0;j<np;j++)text<<m.id<<','<<h<<','<<r.probes<<','<<j<<','<<bank[i].a[0][j]<<','<<bank[i].a[1][j]<<','<<bank[i].a[2][j]<<'\n';
  output[i]=text.str();
  if(!(i%6))cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-init<<endl;
 }
 string s="i,digest,samples,j,separated,whole,slope\n";
 for(auto&v:output)s+=v;save27("cross_"+part,s);
}
}
'''+s[j:]
 s=s.replace('int main(){setup();','int main(){ifstream f("path27/work/compare.f64",ios::binary);f.read((char*)dwell27::dx,sizeof dwell27::dx);assert(f&&f.peek()==EOF);setup();')
 put(lab27/'cross27.cpp',s)
def analyze(save=True):
 labels,v=inputs(False);rows=[]
 for part in ('train','select'):
  Q,G,p=read(part);old={r['i']:r for r in tab27('metric_'+part)}
  for j,values in by(tab27('cross_'+part),lambda q:q['j']).items():
   assert len(values)==len(old)and all(q['digest']==old[q['i']]['digest']and q['samples']==old[q['i']]['samples'] for q in values)
   x=v[int(j)]
   total=lambda k:sum(float(q[k])for q in values)
   a,b,d=map(total,['separated','whole','slope'])
   assert abs(a-((Q@x[:,:,None])[:,:,0]*x).sum())<1e-8 and abs(d-(G*x).sum())<1e-8
   n=1 if part=='train'else len(values)
   r=dict(part=part,variant=labels[int(j)],separate=a/n,whole=b/n,ratio=b/a,linear=d/n)
   rows.append(r)
   if save:print(part,r['variant'],*[round(r[k],5)for k in ('separate','whole','ratio','linear')])
 if save:save27('coherence',rows)
 return rows
if __name__=='__main__':
 if len(sys.argv)==1:generate()
 else:analyze()
