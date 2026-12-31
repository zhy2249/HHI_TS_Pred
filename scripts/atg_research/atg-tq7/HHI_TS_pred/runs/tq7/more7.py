from net7 import *
if __name__=='__main__':
 def unit(a):return fit(*a)
 tasks=[('n2',[48,32,16],35000,.45),('n1',[48,32,16],35000,.25),('n3',[48,32,16],35000,.65),('n4nosplit',[48,32,16],35000,.45)]
 with cf.ProcessPoolExecutor(4)as pool:list(pool.map(unit,tasks))
