from gather import one
from base import *
if __name__=='__main__':
 with ProcessPoolExecutor(3) as ex:write('exposure',list(ex.map(one,ids())))
