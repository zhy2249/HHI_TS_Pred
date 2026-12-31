from screen31 import *
def settings(save=True):
 rows=[]
 for g in (1,3,4,2):
  for a in [[17],[19],[17,19],[17,19,14,23]]:rows.append([g,0,2 if len(a)<3 else 3,9,1,*a])
 for step in (1,3):
  for f in [[17],[19],[17,19],[17,19,14,23]]:rows.append([1,0,step,9,1,*f])
 for form in (0,2):
  for g in (1,4):
   for f in [[17],[17,19,14,23]]:rows.append([g,0,2 if len(f)<3 else 3,9,form,*f])
 # two observations already available in split processing
 for a in ([17,11],[17,19,11],[17,19,20,11],[17,19,20,11,14,23]):
  rows.append([1,0,3,9,1,*a])
 return plan('few',rows,save)
if __name__=='__main__':settings()
