from pathlib import Path as P
import score,hub,sys,os
score.R=P.cwd()
score.sync=lambda:None
name=sys.argv[1]
allmodels=[(ln.split()[0],name+'/streams/'+ln.split()[0],int(ln.split()[1],0)) for ln in P(name,'order.txt').read_text().splitlines()]
score.study(allmodels,name+'/'+sys.argv[2],sys.argv[2:])
