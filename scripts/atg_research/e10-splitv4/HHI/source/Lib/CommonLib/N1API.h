#pragma once
#include "N1Input.h"
namespace n1 {
void gather(Input&,const CodingStructure&,const Partitioner&,const bool*,const CodingUnit*,const CodingUnit*);
void frequency(Input&,const CodingStructure&,const Partitioner&,const CodingUnit*,const CodingUnit*);
void stamp(const CodingUnit&);
}
