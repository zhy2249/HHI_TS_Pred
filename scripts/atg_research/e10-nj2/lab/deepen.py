from dev import *
def do():
 # Independent larger BVI selector panel for checking address-selection stability.
 todo=[
 ('propS',0,0,2,36,0,'fast',230,'greedy'),('propM',1,0,2,32,2,'fast',230,'greedy'),
 ('propHistS',0,0,3,34,0,'all',190,'greedy'),('propHistM',1,0,3,30,2,'all',190,'greedy'),
 ('propEqual',1,0,3,26,0,'fast',190,'greedy'),('propInd',1,0,3,26,3,'fast',190,'greedy')]
 trainplans(todo,'proposal')
 out=[]
 for label,bank,capacity,method,dic,smooth,seed in [
 ('vS30',0,30,0,'fast',230,'propS'),('vS32',0,32,0,'fast',230,'propS'),('vS34',0,34,0,'fast',230,'propS'),('vS36',0,36,0,'fast',230,'propS'),
 ('vS30a',0,30,0,'fast',65,'propS'),('vS30b',0,30,0,'fast',440,'propS'),
 ('vSfast',0,30,0,'fast',260,'preS'),('vSU6',0,30,0,'fast',260,'U6'),
 ('vHS30',0,30,0,'all',190,'propHistS'),('vHS34',0,34,0,'all',190,'propHistS'),
 ('vM26',1,26,2,'fast',230,'propM'),('vM24',1,24,2,'fast',230,'propM'),('vM22',1,22,2,'fast',230,'propM'),('vM20',1,20,2,'fast',230,'propM'),
 ('vM26a',1,26,2,'fast',65,'propM'),('vM26b',1,26,2,'fast',440,'propM'),
 ('vMfast',1,26,2,'fast',260,'preJ'),('vEq26',1,26,0,'fast',190,'propEqual'),('vInd26',1,26,3,'fast',190,'propInd'),
 ('vHM26',1,26,2,'all',190,'propHistM'),('vHM22',1,22,2,'all',190,'propHistM')]:
  out.append((label,bank,0,1,capacity,method,dic,smooth,seed))
 trainplans(out,'second')
 go('second',[(q[0],q[1])for q in out])
if __name__=='__main__':do()
