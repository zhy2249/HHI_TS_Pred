from batch101 import *
from family101 import inject,inline
def one(t,k):
    inject();inline(t,'E',k)
    batch(t,'E',k)
if __name__=='__main__':
    for t,k in [('E1','history'),('E2','carry')]:
        if not (R/t/'decoded.csv').exists():one(t,k)
