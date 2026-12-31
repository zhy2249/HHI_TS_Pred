from price_rd import *
def study():
    self_test()
    configs=[('U32',127,0xD381),('U32-basic',255,0xD382),('U32-res',124,0xD383),('U32-spec',120,0xD384),('U32-sp',3,0xD385)]
    for s,t in [(['main'],'dev'),(['history','dev32','unseen32'],'CE32'),(['hold'],'alt3'),(['extra'],'alt32')]:
        matrix(s,'u'+t,[(tag,'shared',m,code)for tag,m,code in configs])
if __name__=='__main__':study()
