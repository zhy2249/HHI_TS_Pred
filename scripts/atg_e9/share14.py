"""Independent controls for compressed intra corrections, inter calibration and shared reference observations."""
from study14 import *
labels=['parent','intra2','intra6','level2','level6','cross','merge','reuse','carry','prune','lean','basic','low','first','basis','both']
def build():
    s=(t/'price14b.cpp').read_text()
    s=s[:s.index('static const char *comparison')]+'''static const char *comparison[]={'''+','.join('"'+x+'"'for x in labels)+'};\n'+s[s.index('constexpr int N=12;'):]
    s=s.replace('"/joint14_"','"/share14_"').replace('restrict13[4]','restrict13[5]')
    s=s.replace('for(int k=0;k<4;k++)for(int g=0;g<2;g++)','for(int k=0;k<5;k++)for(int g=0;g<2;g++)')
    s=s.replace('root+"/compact14"+char(\'A\'+k)','root+(k==4?string("/residual14A"):string("/compact14")+char(\'A\'+k))')
    s=s.replace('More land{};', 'More land{},reuse{},carry{};bool small=false,hold=false,save=false; unsigned visits[5]{};')
    s=s.replace('   for(int i=0;i<v.count;i++){','''   ofstream nodeslog(path[0]+"/reuse.csv");nodeslog<<"case,frame,total,fine,tier8,hold,save\\n";
   for(int i=0;i<v.count;i++){''')
    s=s.replace('             projectScale(land.u);','''             projectScale(land.u);
             small=q.w*q.h<256;
             hold=price.tier[9]==8&&price.visits>1;
             save=small&&price.visits>1;
             if(!hold)reuse=land;
             if(!save)carry=land;
             visits[0]++;visits[1]+=small;visits[2]+=price.tier[9]==8;visits[3]+=hold;visits[4]+=save;''')
    i=s.index('        if(g==12||g==13){');j=s.index('        for(int z=0;z<M;z++)cost',i)
    s=s[:i]+r'''        if(temporal){
            auto compute=[&](More &source){
               if(g>3&&g!=10)return m;
               copy(land.u+243,land.u+247,source.u+243);
               int score=0,cap=min(sparse[g],int(policy[7][g].size()));
               for(int j=0;j<cap;j++){
                  auto &t=policy[7][g][j];
                  score+=t.val[t.address(rec,source)];
               }
               return unsigned(row(m,(23*score+(score<0?-32:32))/64));
            };
            if(hold)choices[7]=choices[10]=choices[14]=compute(reuse);
            if(save)choices[8]=choices[12]=compute(carry);
            if(price.tier[9]==8)choices[9]=m;
        }
        if(g==12||g==13){
           verify(a.inter<=1,"inter flag");
           Aligned13 f;f.measure(rec.u,g,base);
           uint64_t h=0;
           for(int u=155;u>=152;u--)h=(h<<16)|rec.u[u];
           int seed=AtgE4::delta(c,h,4);
           int q[7]{};int total=q[0]=a.inter?seed:0,dep=0;
           for(auto &test:restrict13[a.inter?1:4][g-12]){
                int slot=0;
                for(int b=0;b<test.depth;b++)slot|=int(f.u[test.f[b]]>test.t[b])<<b;
                total+=test.val[slot];q[++dep]=total;
           }
           verify(dep==6,"incomplete learner");
           auto apply=[&](int z,int depth,bool update=false){
              auto &state=cal[z][g-12];int request=q[depth];
              choices[z]=row(a.inter?r:base,update?state.output(request):request);
              if(update)state.commit(r,y,request);
              calls[g][z]++;
           };
           if(!a.inter){
               apply(1,2);apply(2,6);
               if(g==13){apply(3,2);apply(4,6);}
               for(int b:{5,6,7,8,9,15})apply(b,6);
               if(g==13)for(int b:{10,11,12,13})apply(b,2);
           }else{
               for(int b:{5,6,7,8,9})apply(b,6,true);
               if(g==12)for(int b:{10,11,13,15})apply(b,0);
               if(g==13)apply(13,2,true);
           }
        }
''' +s[j:]
    i=s.index('        if(z==1)verify');j=s.index('        if(!z)verify',i)
    s=s[:i]+'''        if(i&&z==5)verify(out[z].buf==take<uint8_t>(root+"/joint14_joint/"+v.key+"/"+to_string(i)+".rbsp"),"inter mismatch "+v.key);
        if(i&&z==11)verify(out[z].buf==take<uint8_t>(root+"/joint14_deltaOnly/"+v.key+"/"+to_string(i)+".rbsp"),"delta mismatch "+v.key);
''' +s[j:]
    s=s.replace('      for(int g:{12,13}){','''      nodeslog<<v.key<<','<<i;for(auto x:visits)nodeslog<<','<<x;nodeslog<<'\\n';
      for(int g:{12,13}){''')
    s=s.replace('for(int b:{5,6,7,8,9,15})apply(b,6);','for(int b:{6,7,8,9,15})apply(b,6);if(g==13)apply(5,6);')
    assert 'nodeslog' in s and 'restrict13[5]'in s and 'residual14A' in s
    (t/'price14c.cpp').write_text(s);compile_it('price14c')
def study():
    load()
    subprocess.run([r/'price14c',r,','.join(screen),'0'],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    p=[('s10_pairLite','share14_parent',0xe924),('s13_lite','s13_lite',0xe928)]+[('share14_'+k,'share14_'+k,0xea90+j)for j,k in enumerate(labels[1:])]
    price9.rates9(p,r/'share14',screen,False,'s10_pairLite')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':build();study()
