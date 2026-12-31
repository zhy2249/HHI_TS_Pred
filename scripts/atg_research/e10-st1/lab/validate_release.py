from core import *
end=time.time()+2300
while not (tables/'clock_summary.csv').is_file():
 assert time.time()<end
 time.sleep(6)
qa=root/'tests/release_check'
qa.mkdir(exist_ok=True)
src=root/'ST1_release'
a=qa/'V_split01'
if not a.exists():subprocess.run([sys.executable,'-B',src/'lab/select_st.py','V_split01',a],check=True)
assert '#define JVET_BJUT_ATG_E10_ST1 4\n' in(a/'source/Lib/CommonLib/TypeDef.h').read_text()
assert '#define JVET_BJUT_ATG_E10_ST1_SCOPE 20\n' in(a/'source/Lib/CommonLib/TypeDef.h').read_text()
run(['cmake','-S',a,'-B',a/'build','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],qa,'cmake',10)
a1=a/'build/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
args=sum([shlex.split(t.split(' = ')[1])for t in a1.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
checks=[]
for h,f,expect in [(4,20,''),(0,-1,''),(12,-1,''),(0,20,'Invalid ST1 selection'),(13,-1,'Invalid ST1 selection'),(11,20,'Unknown ST1 method/scope pair'),(12,19,'Unknown ST1 method/scope pair')]:
 p=subprocess.run(['g++',*args,'-fsyntax-only','-DJVET_BJUT_ATG_E10_ST1='+str(h),'-DJVET_BJUT_ATG_E10_ST1_SCOPE='+str(f),a/'source/Lib/CommonLib/Contexts.cpp'],stderr=subprocess.PIPE,text=True)
 assert bool(p.returncode)==bool(expect) and expect in p.stderr,(h,f,p.stderr[:350])
 checks.append(dict(st1=h,scope=f,code=p.returncode,reason=expect or 'compile OK'))
write(tables/'guards.csv',checks);log('guards OK',len(checks))
for name in ('H','S','F','V','R','M','X','P','A','K','G','C0','V_split01','M_split01','R_split01','S_split01','X_split01','V_f02','P_split01','K_f13'):
 srcd=root/'tests/native/LB'/name
 assert sha(srcd/'enc.yuv')==sha(srcd/'dec.yuv')==sha(root/'tests/native/LB/Current/enc.yuv')
for n in ['Current','R_split01']:
 b=root/'tests/native/RA'/n
 assert (b/'seek.yuv').read_bytes()==(b/'enc.yuv').read_bytes()[32*128*128*3:]
 assert (b/'seek.log').read_text().count('(OK)')==9
assert sha(root/'tests/native/LB/clean-H/analyser.yuv')==sha(root/'tests/native/LB/H/enc.yuv')
log('native QA OK')
