from pilot import *
def generated():
 c=(R/'pilot_collect.h').read_text()
 c=c.replace('return rate.at(id(tu));','''const auto&b=tu.blocks[COMP_Y];
 return rate.at({tu.cs->slice->m_poc,b.x/128,b.y/128});''')
 (R/'wide.h').write_text(c)
 s=(R/'pilot_sample.h').read_text().replace('"collect.h"','"wide.h"').replace('D,sum,energy','D,sum,energy,type,bidx,tra,dc,n0')
 s=s.replace('tu.mtsIdx[c]!=MtsType::DCT2_DCT2||TU::getNstIdx(tu,c)||','tu.mtsIdx[c]==MtsType::SKIP||')
 s=s.replace('   writer.residual_coding_sign(tu,c);','''   writer.residual_coding_sign(tu,c);
   const MtsType tt=tu.mtsIdx[c];
   if(isMTS(tt)){
     if(!cuCtx.mtsLastScanPos||cuCtx.violatesMtsCoeffConstraint)return;
     int cls=(cuCtx.mtsCoeffAbsSum>32)?2:(cuCtx.mtsCoeffAbsSum>6);
     if(CU::isIntra(*tu.cu) && int(tt)-int(MtsType::MTS_1)>=int(MTS_NCANDS[cls]))return;
   }
   if(isNST(tt)&&(!cuCtx.lfnstLastScanPos||cuCtx.violatesLfnstConstrained[ChannelType::LUMA]))return;
   writer.nst_idx(tu,cuCtx);writer.mts_idx(tu,cuCtx);''')
 s=s.replace('%lld,%d,%d\\n','%lld,%d,%d,%d,%d,%d,%d,%d\\n').replace('(long long)d,sum,energy);','(long long)d,sum,energy,int(tu.mtsIdx[c]),int(CU::isIBC(*tu.cu)),int(TU::getNstIdx(tu,c)),int(q[0]),int(base[0]));')
 s=s.replace(' auto *src=a.buf',' auto *src=a.buf').replace('if(sy!=sycheck||','if((tu.mtsIdx[c]==MtsType::DCT2_DCT2 && sy!=sycheck)||')
 (R/'wide_sample.h').write_text(s)
def widepatch(n,s):
 s=modify(n,s).replace('"collect.h"','"wide.h"').replace('"sample.h"','"wide_sample.h"')
 if n=='DepQuant':
    s=s.replace('const TCoeff defaultQuantisationCoefficient =','const int allTest=firstTestPos;\n  const TCoeff defaultQuantisationCoefficient =').replace('firstTestPos=numCoeff-1;', 'firstTestPos=allTest;')
    s=s.replace('j<numCoeff;j++','j<=firstTestPos;j++')
 return s
def prices(k):
 price=read(P3/'price'/k/'prices.csv')
 nx=(int(source(k)['TQ_W'])+127)//128
 assert len(price)==len(set((a['poc'],a['ctu'])for a in price))
 assert all(a['plain']==a['rd']==a['dq'] and a['wY']=='1' for a in price)
 return ''.join(f"{a['poc']} {int(a['ctu'])%nx} {int(a['ctu'])//nx} {a['plain']}\n"for a in price)
def wide(k,prog='Wide',folder='wide'):
 d=R/folder/k;d.mkdir(exist_ok=True,parents=True)
 (d/'lam.txt').write_text(prices(k))
 rec=run(k,R/prog,d,source(k));rec.update(cost=sha(d/'costs.csv'),lam=sha(d/'lam.txt'))
 (d/'receipt.json').write_text(json.dumps(rec,indent=1))
 print(k,'OK',flush=True)
components=[('TrQuant','Common'),('DepQuant','Common'),('CABACReader','Decoder'),('DecCu','Decoder')]
if __name__=='__main__':
 if 'build'in sys.argv:
    generated();relink(build,S,'Wide','Decoder',components,widepatch)
 for k in keys:wide(k)
