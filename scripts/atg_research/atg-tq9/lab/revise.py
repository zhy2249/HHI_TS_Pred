from pathlib import Path
p=Path('line.cpp');s=p.read_text().replace('int trace){','int trace,int stride){').replace('Edge best[2][2]={{{BIG,0,0},{BIG,0,0}},{{BIG,0,0},{BIG,0,0}}};','Edge best[4][3]; for(auto& ar:best)for(auto& e:ar)e={BIG,0,0};').replace('double rate=rho*fee(m,r)+trust*(a0!=m);\n        double j=w*z*z+rate;auto&c=best[a][m%2];\n        if(j<c.j||(j==c.j&&m<c.mag))c={j,rate,m};','''for(int aa=a;aa<=a+stride;aa+=2){
          double rate=rho*fee(m,r+(stride?aa*80*16:0))+trust*(a0!=m);
          double j=w*z*z+rate;auto&c=best[aa][m==0?0:2-m%2];
          if(j<c.j||(j==c.j&&m<c.mag))c={j,rate,m};
        }''').replace('for(int p=0;p<2;p++){','for(int p=0;p<3;p++){').replace('int t=tr[4*p+s];const auto& e=best[s&1][p];','int t=tr[4*p+s];const auto& e=best[stride?s:s&1][p];')
p.write_text(s)
p=Path('run.py');s=p.read_text().replace('+[ct.c_int]\ndef F','+[ct.c_int]*2\ndef F').replace('tr=tf(g);v=',"tr=H(list(map(int,g if len(g)==12 else g+g[:4])));v=").replace('int(trace))','int(trace),2 if len(rr)>80 else 0)').replace('dg=tr[m%2,s]','dg=tr[4*np.where(m==0,0,2-m%2)+s]').replace('self.args=ptr','self.conditional=np.load(B/\'condition.npy\') if (B/\'condition.npy\').exists() else None\n  self.args=ptr')
p.write_text(s)
