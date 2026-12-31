from env5 import *
def prune(s):
 depth=0;out=[]
 for line in s.splitlines(True):
  if not depth:
   if not line.startswith('#if JVET_BJUT_ATG_E10'):
    out.append(line);continue
   block=''
  if line.startswith('#if'):depth+=1
  block+=line
  if line.startswith('#endif'):depth-=1
  if depth:continue
  if 'e10::capture(cu)' in block or 'setPathMode(' in block:out.append(block)
  if 'e10::enterNode(' in block:
   test='unsigned(canNo) + canQt + canBh + canBv + canTh + canTv > 1'
   out.append(block.replace('if (m_binDecoder.path.mode != 0)',f'if (m_binDecoder.path.mode != 0 && {test})').replace('if (m_path)',f'if (m_path && {test})'))
 assert not depth
 res=''.join(out);assert 'e10::capture(cu)'in res and 'e10::enterNode('in res and 'spectral10'not in res
 return res
if __name__=='__main__':
 for name0 in ['EncoderLib/CABACWriter','DecoderLib/CABACReader']:patch('Lib/'+name0+'.cpp',prune)

