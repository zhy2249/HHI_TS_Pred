from coordinate16 import *
# finer load allocation where storage and invocation limits start to compete
bundle={
 'M1':(12000,2.4e5,.75,.18,250),
 'M2':(12000,3.2e5,.75,.18,250),
 'M3':(16000,1.6e5,.75,.18,250),
 'M4':(12000,3.2e5,.55,.05,25),
 'M5':(12000,3.2e5,.65,.015,5,10),
 'M6':(18000,1.e5,.6,.09,64,8),
 'M7':(18000,1.e5,.75,.5,600),
 'M8':(14000,1.6e5,.95,1.,256)}
if __name__=='__main__':train(bundle,'refine')
