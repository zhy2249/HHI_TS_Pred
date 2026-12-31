from pathlib import Path as P
import sys,zipfile,copy,hashlib
src,target=map(P,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='166101f736459d768cde2f65c6cdc12303e211db7e584bece967824d93904941'
name='source/Lib/CommonLib/Contexts.cpp'
new='source/Lib/CommonLib/E10Models.inl'
with zipfile.ZipFile(src)as z:
 assert new not in z.namelist()
 raw=z.read(name)
 marker=b'#if JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3\n'
 assert raw.count(marker)==1
 prefix,code=raw.split(marker)
 assert len(prefix.splitlines())==423
 body=marker+code
 cpp=prefix+b'#if JVET_BJUT_ATG_E10\n#include "E10Models.inl"\n#endif\n'
 head=b'''// E10 prediction models. Included only by Contexts.cpp.
// Select one group in TypeDef.h and rebuild both encoder and decoder.
//   1  VRM-L     Temporal scores
//   2  W1        Non-temporal scores and QP-specific evaluation
//   3  J3-Add    Joint additive scores
// The shared odds conversion is used only by groups 1 and 3.
#pragma once

'''
 assert body.endswith(b'#endif\n')
 assert b'__LINE__' not in body and b'__FILE__' not in body
 inl=head+body
 assert cpp.split(b'#if JVET_BJUT_ATG_E10\n#include')[0]+inl[len(head):]==raw
 with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as dest:
  for ent in z.infolist():
   dest.writestr(copy.copy(ent),cpp if ent.filename==name else z.read(ent),compresslevel=9)
   if ent.filename==name:
    info=copy.copy(ent);info.filename=new;info.orig_filename=new
    dest.writestr(info,inl,compresslevel=9)
 with zipfile.ZipFile(target)as zz:
  assert zz.namelist()==z.namelist()[:z.namelist().index(name)+1]+[new]+z.namelist()[z.namelist().index(name)+1:]
  assert sum(not i.is_dir() for i in zz.infolist())==324 and zz.testzip() is None
  assert [n for n in z.namelist() if z.read(n)!=zz.read(n)]==[name]
  assert zz.read(new)[len(head):]==body
  print('model sha256',hashlib.sha256(body).hexdigest())
  print('files, lines',len(zz.namelist()),len(cpp.splitlines()),len(inl.splitlines()))
  assert all(P('HHI',name).read_bytes()==zz.read(name) for name in zz.namelist() if not name.endswith('/'))
print('zip',hashlib.sha256(target.read_bytes()).hexdigest(),target.stat().st_size)
