from validation import *
def trainexe(i):
    d=R/f'G{i}';filename='source/Lib/CommonLib/E10ModelWeights.inl'
    if i==3:
        d.mkdir(exist_ok=True)
        for kind in ['CMakeLists.txt','CMakePresets.json','COPYING','Makefile','scripts','source','cmake','cfg','models','tests','thirdparty']:
            p=H/kind
            if p.is_dir():shutil.copytree(p,d/kind,dirs_exist_ok=True)
            else:shutil.copyfile(p,d/kind)
    else:setup(i)
    synced(d/filename,(R/'fitted'/f'g{i}.inl').read_bytes())
    log='updated'+str(i)+'.log'
    print(time.ctime(),'recompile',i,flush=True)
    run(d,['cmake','-S','.','-B','build/dev','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],log)
    run(d,['cmake','--build','build/dev','--target','CabacModelCollect','EncoderApp','DecoderApp','-j4'],log)
    snapshot(i,True)
    print(time.ctime(),'ready',i,flush=True)
if __name__=='__main__':
 for i in (2,1,3):trainexe(i)
 start(True)
