from base import *
extra='kH25_28 kH25_17 kH13_17 kH40_28 kA25_28 kA25_17 kA13_17 kA40_28'.split()
def check():
 v=root/'match.json'
 d=dict(parent=sha(root/'freeze.json'),purpose='matched scalar budget control conditional on H selections, BVI weights only, same CTC windows; no independent blind claim',all=extra,files={str(f.relative_to(root)):sha(f) for m in extra for f in models.glob(m+'.*') if f.suffix in ['.indexed','.atlas']})
 if v.exists():assert pointer(v)==d
 else:write(v,json.dumps(d,indent=2)+'\n')
 print(sha(v))
if __name__=='__main__':check()
