from finalsrc import *
def enhanced(g,e,folder):
 package(g,3 if e==5 else e,folder)
 for name in ['Lib/CommonLib/TypeDef.h','Lib/CommonLib/Picture.h','Lib/CommonLib/AdaptiveLoopFilterEcm.cpp','Lib/EncoderLib/EncGOP.cpp','Lib/DecoderLib/DecLib.cpp','App/EncoderApp/encmain.cpp']:
    f=folder/'source'/name;t=f.read_text()
    if name.endswith('TypeDef.h'):
        t=t.replace('// Select W1 (2) or J3-Add (3) above. All TQ5 profiles use new SPS IDs.', '''// 5: F5 in-loop support-only control. F3 and F5 change reference pictures.
// Select W1 (2) or J3-Add (3) above. All TQ5 profiles use new SPS IDs.''')
        t=t.replace('JVET_BJUT_TQ5 > 4','JVET_BJUT_TQ5 > 5').replace('#define TQ5_MARKS (TQ5_ENABLED && JVET_BJUT_TQ5 != 2)','#define TQ5_MARKS (TQ5_ENABLED && JVET_BJUT_TQ5 != 2 && JVET_BJUT_TQ5 != 5)\n#define TQ5_FEEDBACK (JVET_BJUT_TQ5 == 3 || JVET_BJUT_TQ5 == 5)')
        if e==5:t=t.replace('#define JVET_BJUT_TQ5 3','#define JVET_BJUT_TQ5 5')
    else:
        t=t.replace('JVET_BJUT_TQ5 == 3','TQ5_FEEDBACK').replace('JVET_BJUT_TQ5 != 3','!TQ5_FEEDBACK')
        t=t.replace('F3 leaves tq5Display empty','F3/F5 leave tq5Display empty').replace('Only F3 updates','Only F3/F5 update')
    synced(f,t)
if __name__=='__main__':enhanced(int(sys.argv[1]),int(sys.argv[2]),V/sys.argv[3])
