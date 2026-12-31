 void record(CoeffCodingContext& c,CompID comp){
   static FILE*f=std::fopen("tariff.bin","wb");if(!f)std::abort();
   for(int a=0;a<2;a++){
     int d=getNonzeroTuSize(a?c.height():c.width()),l=floorLog2(d),last=g_groupIdx[d-1];
     for(int i=0;i<d;i++){
        uint32_t price=0;
        auto rate=[&](unsigned id,unsigned b){price+=models[id].estFracBits(b);};
        int g=g_groupIdx[i];
        for(int j=0;j<g;j++)rate(a?c.lastYCtxId(j):c.lastXCtxId(j),1);
        if(g<last)rate(a?c.lastYCtxId(g):c.lastXCtxId(g),0);
        if(g>3){
            bool high=l>=LOG2_SECONDARY_PREFIX_START_SIZE&&g==last;
            if(high){
               int idx=comp==COMP_Y?l-LOG2_SECONDARY_PREFIX_START_SIZE:5+to_underlying(comp)-1;
               rate(a?Ctx::lastYSecondaryPrefix(idx):Ctx::lastXSecondaryPrefix(idx),i==d-1);
            }
            if(!high||i!=d-1){
                int idx=std::max<int>(0,l-LOG2_ID_SUFFIX_CTX_START_SIZE);
                int left=i-g_minInGroup[g],n=((g-2)>>1)-1;
                if(n>=1)rate(a?Ctx::lastYSuffix[comp](idx):Ctx::lastXSuffix[comp](idx),(left>>n)&1);
                price+=((std::max(0,n-1)+(!high||left!=(((1<<n)-1)<<1)))<<SCALE_BITS);
            }
        }
        std::fwrite(&price,4,1,f);
     }
   }
 }
