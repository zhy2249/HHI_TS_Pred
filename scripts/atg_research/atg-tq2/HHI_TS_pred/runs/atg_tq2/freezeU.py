from freeze import *
if __name__=='__main__':
 seal()
 y=dict(name='TQ2-U32',id='0xD381',diagnostic_only=['0xD382','0xD383','0xD384','0xD385'],previous=sha(R/'frozen.json'),hashes={f:sha(R/f) for f in ['joint.cpp','schema.h','engine.h','maps.h','joint_replay.cpp','joint/0_12.tq','joint/1_12.tq','observer.h','wire.h','native.py','TQ2Read']},native=[k for k,x in cat.items() if x['scope']=='hold' or (x['title'] in ('BQMall','Johnny') and x['scope'] in ('history','dev32','unseen32') and x['qp'] in ('22','37'))])
 f=R/'u32.json'
 s=json.dumps(y,indent=2)
 if f.exists():assert f.read_text()==s
 else:f.write_text(s)
 print(sha(f))
