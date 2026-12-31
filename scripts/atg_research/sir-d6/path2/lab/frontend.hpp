#pragma once
#include "provider.hpp"
#include "snapshot.h"
namespace stage2 {
extern unsigned current;
void select(unsigned);
void reset();
int regular(unsigned,unsigned,unsigned,unsigned,const st2::Snapshot&,unsigned,unsigned,unsigned);
int bypass();
void commit(unsigned);
inline unsigned width=1,offset=0;
}
