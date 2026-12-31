from speedtest import *
tests=[('Current',''),('B0',''),('B0','V'),('D0','V'),('D0','')]
for seq in titles:
 for it in range(3):
  for mode,tag in (tests if it%2==0 else reversed(tests)):
   check(mode,tag,it+9,9,seq)
