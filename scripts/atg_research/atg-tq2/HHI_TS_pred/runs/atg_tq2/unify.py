from common import *
s=(R/'potential.cpp').read_text()
i=s.index('    ifstream f(')
j=s.index('    if(train)for',i)
s=s[:i]+'''    vector<Sample> a;
    a.reserve(6750000);
    for(int t=0;t<7;t++){
      ifstream f(phase+"/"+to_string(t)+".raw",ios::binary|ios::ate);
      if(!f)throw runtime_error(phase);
      int m=f.tellg()/sizeof(Sample);f.seekg(0);int begin=a.size();a.resize(begin+m);
      f.read((char*)&a[begin],sizeof(Sample)*m);
      for(int i=begin;i<begin+m;i++){
         a[i].a[86]=t;
         if(t==1){a[i].a[1]=511-a[i].a[1];a[i].y=1-a[i].y;}
      }
    }
    n=a.size();
'''+s[j:]
s=s.replace('int bins=j==0?256:j==1?64:16;','''int bins=j==0?256:j==1?48:16;
      if(g==1&&((j>=32&&j<72)||(j>=72&&j<86)||j>=100))continue;''')
s=s.replace('for(int k=0;k<n;k+=3)val.push_back(a[k].a[j]);','''for(int k=0;k<n;k+=11)if(a[k].a[j]!=0)val.push_back(a[k].a[j]);
      if(val.empty())continue;
      bool negative=*min_element(val.begin(),val.end())<0;
      val.push_back(0);''').replace('if(v.empty())continue;', '''if(negative)v.push_back(-1);
      v.push_back(0);
      sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());''')
s=s.replace('const int size=1024','const int size=2048').replace('.00018f','.000075f').replace('.0025f','.0015f')
(R/'joint.cpp').write_text(s)
