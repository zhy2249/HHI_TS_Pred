#include "CommonLib/E10/State.h"
#include <iostream>
int main(){
using namespace e10;
std::cout<<"item,bytes\n";
#define B(T) std::cout<<#T<<","<<sizeof(T)<<"\n"
B(State);B(Memory);B(Region);B(View);B(Evidence);B(Input);B(Point);
}
