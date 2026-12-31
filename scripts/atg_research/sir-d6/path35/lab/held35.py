from final35 import *
from lock35 import lock
def check(only=False):
 lock(True)
 old=check35.exe
 try:
  check35.exe=reader
  check35.test('check',only)
  if not only:
   previous=check35.save35
   try:
    check35.save35=lambda key,rows:previous("final_"+key,rows)
    check35.bad()
    assert tab35("final_negative")==tab35("negative")
   finally:check35.save35=previous
 finally:check35.exe=old
if __name__=='__main__':check('verify'in sys.argv)
