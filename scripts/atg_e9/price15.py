"""Frozen full, |coefficient| > 1, and small sign hypotheses. Exact range replay and independent truth readback."""
from score15 import *
import shlex
variants=['full','large','pairs']
late=['hold','extra','unseen32','freshB','market']
def build():
    s=(t/'phase15.cpp').read_text()
    s=s.replace('     ofstream out(dir+"/"+key+"/design"+to_string(order)+".u8",ios::binary);','''     ofstream out(dir+"/"+key+"/checked.u8",ios::binary);
     ofstream orientation(dir+"/"+key+"/axis.i8",ios::binary);''')
    s=s.replace('           // Read the truth','           orientation.put(char(basis<0));\n           // Read the truth')
    assert 'orientation.put'in s
    (t/'orientation15.cpp').write_text(s)
    subprocess.run(['g++','-std=c++17','-O3',t/'orientation15.cpp','-o',r/'orientation15'],check=True)
    s=(t/'price14d.cpp').read_text().replace('"/region14_"','"/sandbox15_"')
    s=s.replace("coherence14.h","Atg9Calibration.h")
    audit=(t/'read11.inc').read_text().split('inline int transform(')[0]+'}\n'
    s=s.replace('struct Term{',audit+'struct Term{')
    i=s.index('   const int M=16;');j=s.index('   for(int i=0;i<v.count;i++){',i)
    s=s[:i]+r'''   const int M=16;
   const string labels[4]={"base","full","large","pairs"};
   const string base15=root+"/sign15/"+v.key+"/";
   struct Shift15 { int8_t v[3]; };
   vector<Shift15> changes;if(fs::file_size(base15+"delta.i8"))changes=take<Shift15>(base15+"delta.i8");
   size_t ci=0;
   string path[4];for(int z=0;z<4;z++){
      path[z]=root+"/ep15_"+labels[z]+"/"+v.key;fs::create_directories(path[z]);
   }
   ofstream log(path[0]+"/test.csv");log<<"case,frame,method,n,applied,net_price,local,feedback,first_bytes,last_bytes\n"<<setprecision(16);
''' +s[j:]
    s=s.replace('      Picture f(v.path,v.key,i);','''      vector<array<uint16_t,4>> trajectory;vector<unsigned char>truth15;
      auto ep15=epData(v.path+"/data/"+v.key+"/"+to_string(i));size_t ep=0;
      double amount[4]{},local[4]{};unsigned triggered[4]{},signCount=0;
      Picture f(v.path,v.key,i);''')
    s=s.replace('        if(x.ctx==65534){ref.bypass(x.x);for(auto&y:out)y.bypass(x.x);continue;}',r'''        truth15.push_back(x.x);
        if(x.ctx==65534){
           ref.bypass(x.x);
           auto &hint=ep15.at(ep++);verify(hint.bit==x.x,"EP order");
           bool enabled=hint.site==4433;signCount+=enabled;array<uint16_t,4> request{};
           for(int z=0;z<4;z++){
              int d=enabled&&z?changes.at(ci).v[z-1]:0;
              if(!d){request[z]=512;out[z].bypass(x.x);amount[z]+=1.;continue;}
              request[z]=row(256,d);
              double p=out[z].regular(x.x,request[z],nullptr);
              amount[z]+=p;local[z]+=1-p;triggered[z]++;
           }
           if(enabled)ci++;
           trajectory.push_back(request);continue;
        }''')
    i=s.index('        for(int z=0;z<M;z++)cost')
    s=s[:i]+r'''        auto qbase=choices[1];array<uint16_t,4> request{};
        for(int z=0;z<4;z++){
           amount[z]+=out[z].regular(y,qbase,nullptr);request[z]=qbase;
        }
        trajectory.push_back(request);
        tr.update(c,g,r,y,a);++j;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==j,"tick");cur++;}
      finish(ref,f.events);verify(ref.buf==take<uint8_t>(keyfile(root,v,i)+".rbsp"),"M proof");
      verify(ep==ep15.size()&&truth15.size()==trajectory.size(),"event count");
      for(int z=0;z<4;z++){
        finish(out[z],f.events);
        if(!z)verify(out[z].buf==take<uint8_t>(root+"/s14_merge/"+v.key+"/"+to_string(i)+".rbsp"),"S14-26 control "+v.key);
        pricecheck::Read reader(out[z].buf);
        for(size_t k=0;k<truth15.size();k++){
           unsigned v=trajectory[k][z];
           unsigned decoded=v==512?reader.bypass():reader.regular(v);
           verify(decoded==truth15[k],"inverse");
        }
        reader.end();
        store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);
        log<<v.key<<','<<i<<','<<labels[z]<<','<<signCount<<','<<triggered[z]<<','<<amount[0]-amount[z]<<','<<local[z]<<','<<amount[0]-amount[z]-local[z]<<','<<out[0].buf.size()<<','<<out[z].buf.size()<<'\n';
      }
   }
   verify(ci==changes.size(),"all signs accessed");cout<<v.key<<endl;
 }
}
'''
    assert 'orientation'in (t/'orientation15.cpp').read_text()and 'truth15.push_back'in s
    (t/'integer15.cpp').write_text(s)
    from scale3 import compile_it
    compile_it('integer15')
    files=[t/f for f in ('phase15.cpp','collect15.py','integer15.cpp','score15.py','orientation15.cpp','price15.py')]+[area/f'p0_{k}.model' for k in (45,95)]
    plan=dict(reference='S14-26',fit=train,selection=screen,validation=late,versions=variants,hashes={str(x.relative_to(w)):sha(x)for x in files})
    dest=area/'frozen.json';text=json.dumps(plan,indent=2)+'\n'
    if dest.exists():assert dest.read_text()==text
    else:dest.write_text(text)
    subprocess.run(['sync','-f',area],check=True)
def run(group):
    load()
    plan=json.loads((area/'frozen.json').read_text())
    for name,f in plan['hashes'].items():assert sha(w/name)==f
    tasks=[x for x in inventory()if x[0] in group]
    with futures.ThreadPoolExecutor(3)as pool:valid=list(pool.map(observe,tasks))
    save(area/('verification_'+group[0]+'.csv'),valid)
    keys=[x['case'] for x in valid]
    subprocess.run([r/'orientation15',area,'0'],input='\n'.join(keys)+'\n',text=True,check=True)
    models=[lgb.Booster(model_file=str(area/f'p0_{k}.model'))for k in (95,45)]
    for rec in valid:
        p=area/rec['case'];file=p/'checked.u8'
        if (p/'design0.u8').exists():assert sha(file)==sha(p/'design0.u8')
        x=np.fromfile(file,'u1').reshape(-1,96);axis=np.fromfile(p/'axis.i8','u1')
        assert len(x)==len(axis)==rec['bits'] and (axis<=1).all()
        ir=x[:,28]==0
        scores=np.zeros((len(x),3),dtype=np.int8)
        for j,model in enumerate(models):
            if not ir.any():continue
            logit=model.predict(np.ascontiguousarray(x[ir,:model.num_feature()],dtype='f4'),raw_score=True,num_threads=2)
            v=np.rint(logit*16/np.log(2.)).clip(-48,48)
            scores[ir,j*2]=np.where(axis[ir],-v,v)
        scores[:,1]=np.where(x[:,19]>1,scores[:,0],0)
        scores.tofile(p/'delta.i8')
    subprocess.run([r/'integer15',r,','.join(group),'fixed'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plans=[('s14_merge','ep15_base',0xe92a)]+[('ep15_'+k,'ep15_'+k,0xead0+j) for j,k in enumerate(variants)]
    price9.rates9(plans,r/('s15_'+group[0]),group,True,'s14_merge')
    subprocess.run(['sync','-f',area],check=True)
if __name__=='__main__':
    if sys.argv[1]=='dev':build();run(screen)
    elif sys.argv[1]=='check':run(late)
