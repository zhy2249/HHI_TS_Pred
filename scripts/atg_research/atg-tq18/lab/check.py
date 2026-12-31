from smoke import *
def reject(tested,encoded):
 f=root/'smoke'/encoded/'AI27_a'/'stream.bin'
 log=f.parent/f'wrong_{tested}.log'
 p=subprocess.run(['taskset','-c','7',str(exe(tested,'Decoder')),'-b',str(f)],cwd=f.parent,capture_output=True)
 msg=(p.stdout+p.stderr).decode(errors='replace')
 log.write_text(msg); assert p.returncode!=0 and 'TQ18' in msg,(p.returncode,msg[-410:])
 print('EXPECTED REJECTION',tested,encoded)
def sa(m):
 smoke(m,'LB',27,'a')
 for k in ['Current','B0','D0','off']:
  p=root/'smoke'/k/'AI27_a'/'stream.bin'
  if p.is_file()and k!=m and not(k in ['Current','off']and m=='off'):
   reject(m,k)
   if k!='Current':reject(k,m)
if __name__=='__main__':sa(sys.argv[1])
