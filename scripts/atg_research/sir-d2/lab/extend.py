from base import *
extra='cX2 cX4 cX8 cX14 cY11 cY22 cY34'.split()
def check():
 v=root/'follow.json'
 d=dict(parent=sha(root/'freeze.json'),purpose='exploratory after observing portfolio, BVI weights only, same CTC windows; no independent blind claim',all=extra,files={str(f.relative_to(root)):sha(f) for m in extra for f in models.glob(m+'.*') if f.suffix in ['.indexed','.atlas']})
 if v.exists():assert pointer(v)==d
 else:write(v,json.dumps(d,indent=2)+'\n')
 print(sha(v))
if __name__=='__main__':check()
