from ref import *
import shutil
def fix(label):
    first=R/label/'HHI'
    clean=R/('clean'+label)/'HHI'
    initial=R/('native-plan.json'if label=='P1'else'uplan.json')
    plan=jsonfile(initial);name='source/Lib/DecoderLib/CABACReader.cpp'
    # The research selection and encoder remain frozen.
    s=(first/name).read_text()
    if sha(first/name)==plan['sha'][name]:
        before='  if(tq4::signalled(cs))' if label=='P1' else '  if(ctuRsAddr==0 && tq4u::enabled(cs))'
        assert s.count(before)==1
        s=s.replace(before,'  RExt__DECODER_DEBUG_BIT_STATISTICS_CREATE_SET(STATS__CABAC_BITS__OTHER);\n'+before)
        (first/name).write_text(s)
    assert '  RExt__DECODER_DEBUG_BIT_STATISTICS_CREATE_SET(STATS__CABAC_BITS__OTHER);\n  if('in s
    for rel,expected in plan['sha'].items():
        if rel!=name:assert sha(first/rel)==sha(clean/rel)==expected
    plan['instrumentation_fix']=dict(file=name,old=plan['sha'][name],new=sha(first/name))
    plan['sha'][name]=sha(first/name)
    documentation=R/(label+'-final.json');documentation.write_text(json.dumps(plan,indent=2))
    print(label,plan['instrumentation_fix'])
if __name__=='__main__':
 for label in ['P1','U1']:fix(label)
