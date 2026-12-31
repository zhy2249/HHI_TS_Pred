from common102 import *
import shlex
def measure():
    f='source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
    def opt(p):
        text=p.read_text()
        return sum([shlex.split(x.split(' = ')[1])for x in text.splitlines()if x.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS ='))],[])
    inp=W/'build/vscode-r'/f;hdr=opt(inp)
    ref=MAIN/'build/retrained-cabac-20261211-verified/current'/f
    path=R/'resource';data=[]
    for tag in ('off','W1','U1','V3','V2','U2','P2'):
        root=R/('off'if tag=='off'else 'versions/'+tag)/'HHI';exe=path/('abi'+tag)
        flags=[a.replace(str(W)+'/source/',str(root)+'/source/').replace(str(W)+'/thirdparty/',str(root)+'/thirdparty/')for a in hdr]
        subprocess.run(['g++','-I'+str(root/'source/Lib'),'-I'+str(root/'source/Lib/CommonLib'),*flags,T/'abi102.cpp','-o',exe],check=True)
        vals=map(int,subprocess.check_output([exe],text=True).split())
        v=dict(version=tag,**dict(zip(['decoder','encoder','writer','sps','state','ctx'],vals)))
        for key in ['decoder','encoder','writer','sps','ctx']:v['delta_'+key]=v[key]-(data[0][key]if data else v[key])
        if tag!='off':assert v['state']==v['delta_decoder']==v['delta_encoder']
        print(v,flush=True);data.append(v)
    dump(path/'abi.csv',data)
    def slim(v):return [x for x in v if x.startswith(('-O','-std','-msse','-D','-f')) and '/'not in x]
    flags=dict(source=slim(hdr),off=slim(opt(R/'off/HHI/build/vscode-r'/f)),clean=slim(opt(R/'fromzip/HHI/build/vscode-r'/f)),refbuild=slim(opt(ref))if ref.is_file()else[])
    write(path/'compile.json',json.dumps(flags,indent=1));sync()
if __name__=='__main__':measure()
