from decode import *
from emit import variants
src=proj/'source/Lib/CommonLib'
audit=root/'tests/audit';audit.mkdir(parents=True,exist_ok=True)
keys='nodes neighbours contacts bands residuals references pixel_nodes sample_operands moved_samples motion_entries label_entries label_CU_writes state_B pair_B view_B evidence_B memory_B map_metadata_B'.split()
def build():
 s=(src/'ContextModelling.cpp').read_text()
 pre='''namespace e10 {
#if ST1_SCHEMA == 3
struct ST1Counts{
 unsigned long long data[12]{};
 ~ST1Counts(){
  FILE*f=std::fopen("counts.txt","w");
  if(f){
   for(auto n:data) std::fprintf(f,"%llu ",n);
   std::fprintf(f,"%zu %zu %zu %zu %zu %zu\\n",sizeof(State),sizeof(TemporalPair),sizeof(View),sizeof(Evidence),sizeof(Memory),sizeof(Map6));
   std::fclose(f);
  }
 }
} st1Audit;
'''
 s=replace(s,'namespace e10 {\n#if ST1_SCHEMA == 3\n',pre)
 for j,b in enumerate(['  if (s.mode==1 || s.mode==9 || s.mode==12)','  e={};\n  if(profile==2)', '    ++e.pieces[edge];','    const unsigned band=spanOf(*u,fill);','inline unsigned residual(const CodingUnit &cu)\n{', 'static TemporalPair selectReferences(const Slice &sl)\n{','  unsigned sum=0,lo=65535,hi=0,dx=0,dy=0,dmax=0,peak=0,delta=0,curv=0;', '    unsigned value=unsigned(q[0]);','    return int(buf.buf[std::clamp(v,0,int(buf.height)-1)*buf.stride+std::clamp(u,0,int(buf.width)-1)]);','    const MotionInfo &info=p->m_cs->getMotionInfo(pos);','    unsigned key=map.get(cx,cy),area=key>>4,cls=key&15;', '  m.store(cu.Y(),leafLabel(cu));']):
  assert s.count(b)==(2 if j==9 else 1),(j,b,s.count(b))
  c='++st1Audit.data[%d];'%j
  if j==7:c='st1Audit.data[7]+=4+int(i&&j);'
  s=s.replace(b,b+'\n  '+c if j in (4,5) else c+'\n'+b)
 s=replace(s,'     const int f=s-s1,idx=4*j+i;','     st1Audit.data[7]+=2;\n     const int f=s-s1,idx=4*j+i;')
 temp=audit/'ContextModelling.cpp';obj=audit/'observer.o'
 put(temp,s)
 build_obj(proj,temp,'CommonLib',obj)
 for h,f in variants():
  name=identity(h,f)
  link(proj,'DecoderApp',[obj,root/'builds'/(name+'.o')],audit/('check_'+name))
 log('observers ready')
def one(r,cpu):
 k=r['case'];me=r['method'];h=int(r['group'])
 p=audit/k/me;cmd=audit/('check_'+me)
 path=getfile(k,me)
 if not (p/'done.json').exists():
  run([cmd,'-b',path,'--SEIDecodedPictureHash=1'],p,'check',cpu)
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(p/'check.log').read_text())==cases[k]['md5']
  put(p/'done.json',[sha(cmd),sha(path)])
 else:assert rd(p/'done.json')==[sha(cmd),sha(path)]
 a=dict(zip(keys,map(int,(p/'counts.txt').read_text().split()),strict=True))
 for key,allow in zip(keys[:12],[range(1,13),(2,3),(2,3),(3,),(2,5,),(4,5,6,7,11),(4,7),(4,7),(7,),(6,7),(5,),(5,)]):
  assert (not a[key])or h in allow,(k,me,key,a[key])
 return dict(cfg=r['cfg'],method=me,case=k,**a)
def collect(mode):
 all0=testrows()
 def lane(seq,core):
  out=[]
  for k,gr in all0.items():
   if gr[0]['seq']!=seq or (mode=='pilot'and int(gr[0]['qp'])!=37):continue
   for r in gr[1:]:out.append(one(r,core))
   log('audit',k,len(out))
  return out
 with cf.ThreadPoolExecutor(2)as pool:arr=sum([f.result()for f in [pool.submit(lane,'BQMall',2),pool.submit(lane,'Johnny',8)]],[])
 write(tables/('audit.csv' if mode=='all'else 'pilot.csv'),arr)
 log('audit OK',len(arr))
if __name__=='__main__':
 if 'build'in sys.argv:build()
 if 'pilot'in sys.argv:collect('pilot')
 if 'all'in sys.argv:collect('all')
