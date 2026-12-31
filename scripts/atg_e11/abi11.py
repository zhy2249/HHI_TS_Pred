from common11 import *
import shlex
def measure():
    f='source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
    def opt(p):
        text=p.read_text()
        return sum([shlex.split(x.split(' = ')[1])for x in text.splitlines()if x.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS ='))],[])
    inp=W/'build/vscode-r'/f;hdr=opt(inp)
    ref=MAIN/'build/retrained-cabac-20261211-verified/current'/f
    path=R/'resource';path.mkdir(exist_ok=True);data=[]
    for tag in ('off',*sys.argv[1:]):
        root=W if tag=='off' else R/'versions'/tag/'HHI';exe=path/('abi'+tag)
        flags=[a.replace(str(W)+'/source/',str(root)+'/source/').replace(str(W)+'/thirdparty/',str(root)+'/thirdparty/')for a in hdr]
        if tag=='off':flags.append('-DJVET_BJUT_ATG_E11=0')
        subprocess.run(['g++','-I'+str(root/'source/Lib'),'-I'+str(root/'source/Lib/CommonLib'),*flags,T/'abi11.cpp','-o',exe],check=True)
        vals=map(int,subprocess.check_output([exe],text=True).split())
        v=dict(version=tag,**dict(zip(['decoder','encoder','writer','sps','state','ctx'],vals)))
        for key in ['decoder','encoder','writer','sps','ctx']:v['delta_'+key]=v[key]-(data[0][key]if data else v[key])
        if tag!='off':assert v['state']==v['delta_decoder']==v['delta_encoder']
        print(tag,v["state"],v["delta_decoder"],flush=True);data.append(v)
    dump(path/'abi.csv',data)
if __name__=='__main__':measure()


