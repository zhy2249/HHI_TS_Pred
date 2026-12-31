from regression import *
def other(i):
 d=R/f'G{i}'
 assert d!=H and d.is_dir()
 # Use a second independently generated candidate with the same new group ID.
 p=d/'source/Lib/CommonLib/E10ModelWeights.inl'
 src=R/f'fitted/sparse{i}.inl'
 assert sha(src)!=sha(R/f'fitted/g{i}.inl')
 synced(p,src.read_bytes())
 run(d,['cmake','--build','build/dev','--target','DecoderApp','-j2'],f'other{i}.log')
 for fmt in ['LB','RA']:
    stream=R/'verify/trained'/f'g{i}'/fmt/'v.bin'
    invoke([d/'bin/release/DecoderApp','-b',stream],'E10 weight fingerprint mismatch')
    print('different tag rejected',i,fmt,flush=True)
for g in [1,2,3]:other(g)
