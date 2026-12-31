from pathlib import Path as P
p=P('line.cpp');s=p.read_text().replace('int variant,double* tail){','int variant,double* tail,int endmode){').replace('int band=(k==len-1)?1:0;', '''int band=(k==len-1)?1:0;
      int depth=(endmode&&k==0&&!band)?2:stride;''').replace('double d=center(m?2*m-a:0,h,delta+band*65);\n        double z=x-d;\n        for(int aa=a;aa<=a+stride;aa+=2){','''for(int aa=a;aa<=a+depth;aa+=2){
          int sub= (endmode&&k==0&&!band)?2+aa:band;
          double d=center(m?2*m-a:0,h,delta+sub*65);
          double z=x-d;''').replace('best[stride?s:s&1]', 'best[depth?s:s&1]')
p.write_text(s)
p=P('run.py');s=p.read_text().replace('+[ct.c_void_p]\ndef F','+[ct.c_void_p,ct.c_int]\ndef F').replace('alt=C,tail=None','alt=C,tail=None,dc=None').replace('rr=getattr(self,rate);','''if dc is not None:v=np.concatenate([v]+[table(row)for row in dc])
  rr=getattr(self,rate);''').replace('else tail.ctypes.data)','else tail.ctypes.data,int(dc is not None))').replace('self.d,v[65:]);dist=', '''self.d,v[65:130])
  if dc is not None:
   for bit in range(4):
    a=(self.e-self.l)[self.l>0];a=a[s[a]==bit]
    z[a]=center(m[a],s[a],self.d[self.u[a]],table(dc[bit]))
  dist=''')
p.write_text(s)
