"""Fixed ablation grid. No optimisation over QP, title or temporal location."""
from combine import *
program=(t/'temporal9.cpp').read_text()
i=program.index('        int caps[]');j=program.index('          cost[g][z]',i)
program=program[:i]+'''        // A: mid without bonus level table, B: also omit M at inter Sig, C: omit at all Sig.
        // D: increase spend on inter decisions; E: retain compact intra, use same inter as D.
        const int mid=limit(1,g,true),low=limit(2,g,true);
        int sparse[]={11,9,8,8,5,8,7,7,3,4,8,2,0,0,3,3,1,2,2,5};
        int caps[]={mid,mid,mid,a.inter?sparse[g]:mid,a.inter?sparse[g]:low};
        if(g==12||g==13)for(auto &h:caps)h=0;
        for(int z=0;z<N;z++){
          const int h=min(int(features.size()),caps[z]);
          const int s=score[h],step=(23*s+(s<0?-32:32))/64;
          unsigned v2=step?row(m,step):m;
          if(g==12&&((z>=1&&a.inter)||z==2||z==4))v2=r;
'''+program[j:]
program=program.replace('const bool temporal=a.inter&&g!=12&&g!=13;','').replace('{"high","med","lite","base","static"}','{"A","B","C","D","E"}')
(t/'thin.cpp').write_text(program)
def calc(tags):
    load()
    subprocess.run(['g++','-O3','-std=gnu++17','-fopenmp','-I'+str(w/'scripts/atg_e85'),'-I'+str(w/'source/Lib/CommonLib'),t/'thin.cpp','-o',r/'thin'],check=True)
    for tag in tags:
        subprocess.run([r/'thin',r,tag,'cut'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        subprocess.run(['sync','-f',r],check=True)
    plans=[('s2_med','s2_med',0xe916),('s2_high','s2_high',0xe915)]+[('cut_'+name,'cut_'+name,0xe920+i)for i,name in enumerate('ABCDE')]
    price9.rates9(plans,r/'cut_eval',tags,True,'s2_med')
if __name__=='__main__':calc(['main','classB','history','dev32'])
