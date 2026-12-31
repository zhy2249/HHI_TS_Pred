from pathlib import Path
import math
with Path("basis_table.h").open("w") as f:
    print('#pragma once\n#include <cstdint>\nnamespace lift {',file=f)
    for n in (4,8,16,32):
        values=[round(16384*math.cos(math.pi*(x+.5)*k/n)*math.sqrt((2 if k else 1)/n)) for k in range(n) for x in range(n)]
        lam=[round(16384*4*math.sin(math.pi*x/(2*n))**2)for x in range(n)]
        print('inline constexpr int16_t T%d[]={%s};'%(n,','.join(map(str,values))),file=f)
        print('inline constexpr int32_t L%d[]={%s};'%(n,','.join(map(str,lam))),file=f)
    print('inline const int16_t* dct(int n){return n==4?T4:n==8?T8:n==16?T16:T32;}',file=f)
    print('inline const int32_t* eigen(int n){return n==4?L4:n==8?L8:n==16?L16:L32;}',file=f)
    print('}',file=f)
