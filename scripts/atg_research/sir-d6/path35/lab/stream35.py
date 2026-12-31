from thirtyfive import *
def emit(save=True):
 g=(lab35/'deploy35.hpp').read_text().replace('pathwire35','view35').replace('namespace batch35{','namespace test35{\nusing namespace batch35;')
 g=g.replace('  using Temporary=typename Base::Temporary;','  using Temporary=typename Base::Temporary;\n  __m128i current;int partial;')
 g=g.replace('   int score=64*s+', '''   current=x;
   partial=64*s+step28::dot(_mm_add_epi32(_mm_madd_epi16(read8(v.correction),x),_mm_madd_epi16(_mm_srai_epi16(r,6),z)));
   int score=64*s+''')
 g=g.replace(" Plan settings"," batch35::Plan settings")
 g=g.replace("__m128i current;int partial;","__m128i current,Z,field;int partial;").replace("current=x;","current=x;Z=z;field=F;")
 assert 'int partial' in g and 'current=x;'in g
 if save:put(lab35/'view35.hpp',g)
 assert (lab35/'view35.hpp').read_text()==g
if __name__=='__main__':emit()
