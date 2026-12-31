#pragma once
#include "NXInput.h"
namespace nx {
void setup(Input*,unsigned,const CodingUnit&,const Partitioner&,const CodingUnit*,const CodingUnit*);
void startLast(Input&,const TransformUnit&,CompID,unsigned,unsigned,unsigned,unsigned);
}
