from base import *
s=(lab/'choose.cpp').read_text()
s=s.replace('int t,n,nf;vector<Info>', 'int t,n,nf;vector<int>pre;vector<Info>').replace('Data(int t0,int nfeat)','Data(int t0,int nfeat,int fold)')
s=s.replace('  assert(f.end());','''  assert(f.end());File mo("work/"+to_string(t)+".packet");
  for(int i=0;i<n;i++){
   auto*buf=(const signed char*)mo.next(8);
   assert(buf[5]==a[i].y&&buf[6]==a[i].id);
   pre.push_back(buf[fold==9?4:fold]);
  }
  assert(mo.end());''',1)
s=s.replace('int b=odds(e.row,step[i]);','int b=odds(e.row,d.pre[i]+(step[i]*3/4));')
s=s.replace('Data d(t,nf);','Data d(t,nf,fold);')
write(lab/'pair_choose.cpp',s)

