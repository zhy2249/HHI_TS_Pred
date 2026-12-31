from fresh101 import start,folder,R,P,sys,time
tag,after=sys.argv[1:3]
for _ in range(1100):
    if (R/tag/'decoded.csv').exists()and (folder/(after+'_curves.csv')).is_file():break
    time.sleep(3)
else:raise TimeoutError((tag,after))
start(tag)
