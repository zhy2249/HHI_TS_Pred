from twentytwo import *
from causal22 import verify
def freeze():
 verify()
 assert sha(pub21/'frozen.json')=='bbade37bb805c8a2259c7447dedbc039fd1b8a2f458bafb2078aefc7548a66a3'
 pieces=[lab22/a for a in ['reuse22.py','Fuse22.cpp','Reuse22.cpp','reuse22.hpp','fuse22.hpp','exact22.cpp','native22.py','seal22.py']]
 pieces+=[work22/k for k in ['Reuse22','Fuse22']]+[pub21/'frozen.json',tb22/'exact.csv',tb22/'causal_points.csv',root/'path2/tables/panel.csv']
 assert len(tab22('causal'))==168 and all(co[x['i']]['part']=='select'for x in tab22('causal'))
 doc=dict(parent='Split21',identity='0xD699',fixedBytes=47457,extraObject=64,change='Two-level exact partial sum reuse. Fuse22 drops unused input materialization and combines clipping. Preserves all arithmetic rows.',development='BVI select only, fixed parameters inherited, no new fitting.',primary='Fuse22',controls=['Current','567','Split21','Reuse22'],range='44 existing streams for Fuse22. All five decoders timed on same 6, six or more balanced passes. No encoding or model changes.',files={str(f.relative_to(root)):sha(f)for f in pieces})
 name=pub22/'frozen.json';s=json.dumps(doc,indent=2)+'\n'
 if name.exists():assert name.read_text()==s
 else:put(name,s)
 return sha(name)
if __name__=='__main__':print(freeze())
