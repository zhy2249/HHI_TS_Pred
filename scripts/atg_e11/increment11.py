from timing11 import *
if __name__=='__main__':
    while not all((R/k).is_file()for k in ['timing/scale/totals.csv','V4/decoded.csv','native/V_direct.csv']):time.sleep(5)
    run('increment',2,['Current','K2','W1','M4','B2','F4','F5','V2','V3','V4'])

