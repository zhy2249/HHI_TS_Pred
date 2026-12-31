from robust10 import *
def install():
 s=(lab10/'learn10.cpp').read_text()
 s=patch(s,'#include <omp.h>','''#include <omp.h>
string checkpoint10(int index,int epoch){
 return "path10/work/opt"+to_string(H)+"_"+to_string(index)+"_"+to_string(epoch)+".state";
}
void persist10(Learn&q,int k,int epoch,bool writing){
 string name=checkpoint10(k,epoch),tmp=name+".part";
 FILE*f=fopen((writing?tmp:name).c_str(),writing?"wb":"rb");assert(f);
 auto bytes=[&](void*d,size_t n){size_t r=writing?fwrite(d,1,n,f):fread(d,1,n,f);assert(n==r);};
 int header[6]={10,H,k,epoch,Extended,0};bytes(header,sizeof header);
 assert(header[0]==10&&header[1]==H&&header[2]==k&&header[3]==epoch&&header[4]==Extended);
 bytes(&q.it,sizeof q.it);
 for(auto*set:{&q.x,&q.vel,&q.root})bytes(set->data(),set->size()*sizeof(Vec));
 bytes(q.step.data(),q.step.size()*sizeof(int));assert(q.touched.empty());
 if(writing){assert(!fflush(f));assert(!fsync(fileno(f)));}else{assert(fgetc(f)==EOF);}
 assert(!fclose(f));
 if(writing){assert(!rename(tmp.c_str(),name.c_str()));int fd=open("path10/work",O_RDONLY|O_DIRECTORY);assert(fd>=0&&fsync(fd)==0&&!close(fd));}
}''')
 s=patch(s,'assert(argc==4);','assert(argc==5);int resume=stoi(argv[4]);')
 s=patch(s,' ofstream log(',''' if(resume)for(int k=first;k<last;k++)persist10(*model[k],k,resume,false);
 ofstream log(''')
 s=patch(s,'to_string(first)+".csv"', 'to_string(first)+"_"+to_string(resume)+".csv"')
 s=patch(s,'for(int epoch=1;','for(int epoch=resume+1;')
 s=patch(s,'  cerr<<"saved "', '''  for(int k=first;k<last;k++)persist10(*model[k],k,epoch,true);
  cerr<<"saved "''')
 put(lab10/'resume10.cpp',s)
if __name__=='__main__':install()

