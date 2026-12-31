from common import *
import math
def produce():
    # All encoders and decoders consume the same frozen integers.
    data=[round(128*math.tanh(i/128.))for i in range(513)]
    power=[round(2.**(i/32.)*(1<<20)) for i in range(257)]
    with (R/'maps.h').open('w') as out:
        out.write('#pragma once\nnamespace tq2 {\n')
        out.write('inline constexpr unsigned char H[513]={'+','.join(map(str,data))+'};\n')
        out.write('inline constexpr unsigned Exp[257]={'+','.join(map(str,power))+'};\n}\n')
if __name__=='__main__':produce()
