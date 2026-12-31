from native_st import *
def sanity():
 tests=[enc(name,'LB',5,10) for name in ('off','clean-H')]
 write(tables/'clean.csv',tests)
 bad=[]
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 for a,b in [('H','S'),('V','V_split01'),('V_split01','V_f02'),('off','H'),('K_f13','K')]:
  result=subprocess.run([root/'bin'/a/'DecoderApp','-b',root/'tests/native/LB'/b/'v.bin'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  msg=result.stdout.decode(errors='replace')
  assert result.returncode and ('ST1 identity mismatch' in msg or 'requires ST1 support' in msg),msg[-460:]
  bad.append(dict(decoder=a,stream=b,code=result.returncode,rejection='ST1 identity mismatch' if a!='off' else 'requires ST1 support'))
 write(tables/'negative.csv',bad)
 log('malformed identity checks',len(bad))
if __name__=='__main__':sanity()
