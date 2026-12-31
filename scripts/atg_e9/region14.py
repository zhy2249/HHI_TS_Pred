"""Region-specific substitute for repeated observation. High model only at appropriate support."""
from study14 import *
labels=['parent','merge','both','center','full','delta','plain','short','fineD','fine','peak','anchor','skip','pair','region','regionD']
def build():
    s=(t/'price14c.cpp').read_text()
    s=s[:s.index('static const char *comparison')]+'''static const char *comparison[]={'''+','.join('"'+x+'"'for x in labels)+'};\n'+s[s.index('constexpr int N=12;'):]
    s=s.replace('"/share14_"','"/region14_"').replace('policy[8][20]','policy[9][20]')
    s=s.replace('family<8','family<9').replace('   if(family&&(g==12||g==13))continue;', '   if(family&&(g==12||g==13))continue;\n   if(family==8&&g>3&&g!=10)continue;')
    s=s.replace('root+(family==1?', 'root+(family==8?"/center14/":family==1?')
    s=s.replace('bool small=false,hold=false,save=false;', 'bool small=false,mid=false,hold=false,save=false;').replace('small=q.w*q.h<256;', 'small=q.w*q.h<256;mid=q.w*q.h<1024;')
    s=s.replace('int S[N]{};','int S[N]{},cheap=0,brief=0,pairScore=0;')
    s=s.replace('            price.total++;','''            price.total++;
            pairScore=col;
            if(focus){cheap=sum(8,6);brief=sum(8,2);}''')
    i=s.index('        if(temporal){');j=s.index('        if(g==12||g==13){',i)
    s=s[:i]+'''        if(temporal){
            auto calc=[&](int score){return row(m,(23*score+(score<0?-32:32))/64);};
            if(price.tier[9]==8){
                for(int z:{3,4,5,6})choices[z]=calc(cheap);
                choices[7]=calc(brief);choices[12]=m;
            }
            if(small){
                for(int z:{8,9,13,14,15})choices[z]=calc(cheap);
            }else if(price.tier[9]!=1){
                choices[13]=calc(pairScore);
                if(mid)choices[14]=choices[15]=calc(pairScore);
            }
            choices[10]=calc(S[1]);
        }
''' +s[j:]
    i=s.index('           if(!a.inter){');j=s.index('        for(int z=0;z<M;z++)cost',i)
    s=s[:i]+'''           if(!a.inter){
               for(int b:{1,2,4,5,6,7,8,9,10,12,13,14,15})apply(b,6);
           }else{
               for(int b:{1,4,10})apply(b,6,true);
               if(g==12)for(int b:{2,5,8,12,15})apply(b,0);
           }
        }
''' +s[j:]
    i=s.index('        if(i&&z==5)verify');j=s.index('        if(!z)verify',i)
    s=s[:i]+'''        if((label=="dev")&&(z==1||z==2))verify(out[z].buf==take<uint8_t>(root+"/share14_"+comparison[z]+"/"+v.key+"/"+to_string(i)+".rbsp"),"control mismatch "+v.key);
        if(z==11)verify(out[z].buf==take<uint8_t>(root+"/s10_pairLite/"+v.key+"/"+to_string(i)+".rbsp"),"anchor mismatch "+v.key);
''' +s[j:]
    s=s.replace('        if(!z)verify','        if(!z)verify')
    # No repeated anchor in the export. z11 uses the dynamic anchor on inter with the unmodified intra path.
    s=s.replace('for(int b:{1,4,10})apply','for(int b:{1,4,10,11})apply').replace('if(z==11)verify(out[z].buf==take<uint8_t>(root+"/s10_pairLite/"+v.key+"/"+to_string(i)+".rbsp"),"anchor mismatch "+v.key);','')
    assert 'center14' in s and 'if(temporal)' in s
    (t/'price14d.cpp').write_text(s)
    compile_it('price14d')
def study():
    load()
    subprocess.run([r/'price14d',r,','.join(screen),'dev'],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    p=[('s10_pairLite','region14_parent',0xe924),('s13_lite','s13_lite',0xe928),('s13_high','s13_high',0xe926)]+[('region14_'+k,'region14_'+k,0xeab0+j)for j,k in enumerate(labels[1:])]
    price9.rates9(p,r/'region14',screen,False,'s10_pairLite')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':build();study()
