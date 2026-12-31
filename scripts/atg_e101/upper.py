from batch101 import *
from wide101 import inject,inline
for t,group,m in [('F1','F','width'),('F2','F','compact')]:
    if (R/t/'decoded.csv').exists():continue
    inject();inline(t,group,m);batch(t,group,m)
