#pragma once
#include "NXInput.h"
namespace nx {
void setup(Input*,unsigned,const CodingUnit&,const Partitioner&,const CodingUnit*,const CodingUnit*);
void cuMode(Input&,const CodingUnit&,unsigned);
void startLast(Input&,const TransformUnit&,CompID,unsigned,unsigned,unsigned,unsigned);
void levelStart(Input&,int,int,int,int,int,int,int,int);
}
