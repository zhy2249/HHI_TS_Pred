from fields import *
def diagnostics():
 out=[]
 for k,mods in [(1,'VRMGX'),(2,'PHSFAKC'),(3,'VRMGPHSFAKX')]:
  for m in mods:
   base=next(a for a in read(D/'module_counts.csv')if a['group']==str(k) and a['remove']==m)if m!='C'else {}
   n={(1,'V'):27,(1,'R'):28,(1,'M'):29,(1,'G'):30,(1,'X'):46,(2,'C'):39,(3,'X'):47}.get((k,m))
   if n is None:n=32+'PHSFAK'.index(m)if k==2 else 16+'VRMGPHSFAK'.index(m)
   out.append(dict(key=f'D{k}_{m}',group=k,drop=m,reference={1:'01_vrm_m1',2:'02_w1',3:'03_j3_m1'}[k],operation='feedback_off' if m=='C'else 'conditional_score',removed_slots=base.get('removed_slots',''),affected_tables=base.get('affected_tables',''),refit_control={1:26,2:31,3:15}[k],refit_minus=n))
 write('frozen_checks.csv',out)
if __name__=='__main__':diagnostics()
