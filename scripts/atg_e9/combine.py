from foundation import *
from more import paths
import price9,check_native
from remux import rewrite,signal
import statistics as st
def inventory():
    return list(cases())+list(paths())
def load():
    arr=inventory()
    price9.cases=lambda:iter(arr);check_native.cases=price9.cases
    price9.digits.update(PartyScene=50,KristenAndSara=60,MarketPlace=60,RitualDance=60)
def price(dest,tags,control=None):
    load()
    candidates=[('s1_med','s1_med',0xe913),('s1_full','s1_full',0xe912)]
    candidates.extend(('s2_'+model,'s2_'+model,0xe915+i)for i,model in enumerate(['high','med','lite','base','static']))
    price9.rates9(candidates,r/dest,tags,True,control=control)
if __name__=='__main__':price(sys.argv[1],sys.argv[2].split(','),'s1_med')

