from twelve import *
import numpy as np
def compile_priors():
 mat=np.fromfile(work12/'lag12.dat',dtype='<i2').reshape(6,4,6,2)
 assert not mat[0,:,4:].any() and not mat[1,:,5].any()and abs(mat[:2]).max()<512
 s='#pragma once\nnamespace lagpulse{\n'
 for iso,tag in [(0,'prior4'),(1,'prior6')]:
  a=mat[iso].ravel()
  s+='inline constexpr Prior12 '+tag+'={{'+','.join(map(str,a))+'}};\n'
 put(lab12/'priors12.hpp',s+'}\n')
if __name__=='__main__':compile_priors()
