#include "intgate.hpp"
int main(){
 node5::Node<false,2> big;node5::Node<true,2> light;
 big.generate();light.generate();
 big.load("path5/work");light.load("path5/work");
}
