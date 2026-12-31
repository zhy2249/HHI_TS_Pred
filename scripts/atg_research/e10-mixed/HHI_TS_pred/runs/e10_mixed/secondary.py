from acceptance import *
from tempfile import TemporaryDirectory
def test():
 table=[]
 for label in ['LB','RA']:
    p=R/'pilot'/label/'old0';v=load(p/'ok.json')
    for name in ['prod1','prod2','prod3','ref','stock']:
        with TemporaryDirectory(dir=R)as td:
            d=P(td)
            e=checkdec(name,p/'v.bin',v['sample'],v['n'],d/'decoder.log',d/'rebuilt.yuv','')
        table.append(dict(label=label,program=name,frames=v['n'],stream=v['stream'],sha=e,rec=v['sample']))
 save('results/legacy_dec.csv',table)
 with TemporaryDirectory(dir=R)as td:
    h=R/'frozen/source/Lib/CommonLib/TypeDef.h';input_h=h.read_text()
    for bad in ('4','-1','no_retrain'):
        text=input_h.replace('#define CABAC_RETRAINED_INIT 1','#define CABAC_RETRAINED_INIT 0') if bad=='no_retrain'else input_h.replace('#define JVET_BJUT_ATG_E10 3','#define JVET_BJUT_ATG_E10 '+bad)
        hh=P(td)/'TypeDef.h';hh.write_text(text)
        cp=subprocess.run(['g++','-D__COMMONDEF__','-std=c++17','-E','-x','c++','-I',h.parent,hh],capture_output=True)
        assert cp.returncode and b'Select E10 mode 0..3 with retrained CABAC enabled'in cp.stderr
 print('legacy decoder and preprocessor checks pass',len(table))
if __name__=='__main__':test()
