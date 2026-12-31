from four import *
templates=root/'path3/lab'
s=(templates/'doctc.py').read_text().replace('from proj','from four').replace("previous/'tables/ctc.csv'","root/'path3/tables/ctc.csv'").replace('matrix3.json','matrix4.json').replace('pair.json','scheme.json').replace('750e26d21fd66e0c733dfbc2f591d7b0b959821c2c715b69aaa445e337eac238','620a807c5f58b3bcfe308f64e3e4badfe8ac58c4cb213393783a97c94bd503eb')
s=s.replace("0xd638:'Flux8',0xd683:'R38',0xd643:'R10'","0xd683:'R38',0xd684:'P128',0xd644:'L128'")
s=s.replace("frozen=['R38','R10'];labels=['Current','567','A4','Flux8']","frozen=['P128','L128'];labels=['Current','567','A4','R38','R10']")
s=s.replace("'Flux8':previous/'work/ReadD6','R38':wk/'Read03','R10':wk/'Read03'","'R38':root/'path3/work/Read03','R10':root/'path3/work/Read03','P128':wk/'Read04','L128':wk/'Read04'")
s=s.replace("identities['A4']='0xD5A4'", "identities['A4']='0xD5A4';identities['R10']='0xD643'")
s=s.replace("def file0(x,l):return (folder(x) if l in frozen else origin(x))/(l+'.bin')","def data_dir(x,l):return folder(x) if l in frozen else root/'path3/work/ctc'/x['cid'].zfill(3) if l in ('R38','R10')else origin(x)\ndef file0(x,l):return data_dir(x,l)/(l+'.bin')")
s=s.replace("assert len(index)==220","old.update(json.loads((root/'path3/release/matrix3.json').read_text()))\n assert len(index)==264")
s=s.replace("labels[:4]","labels[:5]").replace("(w/('once_'","(data_dir(x,label)/('once_'")
s=s.replace("replay3","replay4").replace("cid,wk,stem","cid,root/'path3/work',stem")
s=s.replace("('Flux8','R10','R38','A4')","('P128','L128','R10','R38','A4')")
put(srcdir/'ctc4.py',s)
s=(templates/'rd3.py').read_text().replace('from proj','from four')
s=s[:s.index('ids=[')]+"""ids=['Current','567','A4','R38','R10','P128','L128']
pairs=[(n,'Current')for n in ids[1:]]+[(n,'567')for n in ids[2:]]+[(n,b)for n in ids[5:]for b in ['A4','R38','R10']]+[('P128','L128')]
"""+s[s.index('def project'):]
put(srcdir/'rd4.py',s)
s=(templates/'timing3.py').read_text().replace('from doctc','from ctc4').replace("['Current','567','Flux8','R10','R38']","['Current','567','R38','L128','P128']").replace('Flux8','R38').replace('vsFlux','vsR38').replace('264','308')
put(srcdir/'time4.py',s)

