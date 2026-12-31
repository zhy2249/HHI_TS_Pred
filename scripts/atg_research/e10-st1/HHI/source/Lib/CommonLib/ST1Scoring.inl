// ST1 per-build static tables. Only the requested profile is compiled.
#if JVET_BJUT_ATG_E10_ST1 == 1 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=1;
const unsigned identity=0xCF01u;
const char revision[]="E10-M1-ST1 id=01 module=H scope=-1 run=H";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={7,-10,-11,-6,11,2,8,-7,0,0,-26,-25,0,0,-32,-44,0,0,-1,1,0,0,0,0,0,0,-2,-15,0,0,-12,-5};
constexpr int8_t f0_1[]={3,-9,-42,-20,3,-5,-10,-2,-9,8,0,-5,5,1,-3,-4,0,0,-13,-9,0,0,8,-4,0,0,0,0,0,0,-6,-2};
constexpr int8_t f0_2[]={2,0,0,0,-1,0,0,0,-5,0,0,0,11,0,0,0,-1,0,15,-6,-3,0,23,8,4,0,6,-10,-10,0,28,-14};
constexpr int8_t f0_3[]={40,1,9,1,0,-5,0,0,0,0,27,7,0,0,0,-3,0,-1,0,-5,0,-2,0,-3,0,0,0,1,0,0,0,-21};
constexpr int8_t f0_4[]={3,-21,0,-10,0,23,0,-5,17,0,11,34,0,0,-13,22,-6,-16,0,-7,-1,30,0,2,4,0,-14,3,0,0,-15,19};
constexpr int8_t f0_5[]={29,-1,10,8,0,0,0,0,21,2,-22,-1,0,0,0,0,0,0,0,0,0,0,0,0,1,-2,-9,0,54,1,9,-1};
constexpr int8_t f0_6[]={-3,11,0,0,1,-8,0,-4,-2,0,0,0,0,12,0,-3,0,0,0,-2,0,0,0,13,0,0,0,-11,0,0,0,2};
constexpr int8_t f0_7[]={3,-2,0,0,6,0,0,0,-6,-9,0,0,13,19,0,0,10,7,-5,-2,1,-4,0,0,-16,30,0,0,19,6,-1,0};
constexpr int8_t f0_8[]={0,-4,0,-4,-5,16,10,-4,0,0,0,0,0,0,0,0,0,0,-1,12,0,0,-14,8,0,0,0,-14,0,0,0,0};
constexpr int8_t f1_0[]={0,0,0,2,0,0,0,-3,-45,13,-29,4,0,57,0,6,0,0,-22,2,0,0,0,-3,-31,5,-47,-10,0,12,0,20};
constexpr int8_t f1_1[]={0,6,0,2,-50,1,-18,0,0,0,0,0,0,-16,0,-3,0,12,0,-7,16,-4,-12,-7,0,33,0,-2,-24,3,-46,-2};
constexpr int8_t f1_2[]={-30,-3,21,0,-41,2,-17,-1,0,-1,0,4,0,-4,-4,-5,0,0,-17,3,0,0,-26,3,0,0,0,0,0,0,2,-10};
constexpr int8_t f1_3[]={7,0,-2,0,0,0,6,0,0,0,0,0,-1,0,0,0,-3,9,-7,0,14,22,13,9,0,0,0,0,-4,13,0,-2};
constexpr int8_t f1_4[]={-14,0,0,9,0,0,0,0,1,0,1,17,0,0,0,0,8,-6,11,19,-7,-40,1,11,-14,20,-8,15,11,1,-5,-4};
constexpr int8_t f1_5[]={-12,-1,-3,2,21,4,24,6,-2,11,-6,-15,0,1,-5,-2,-1,-3,-1,-5,1,2,-3,-20,-10,1,-24,0,1,3,-3,-23};
constexpr int8_t f1_6[]={0,2,-2,0,-3,-6,0,0,2,0,-1,45,0,0,0,0,-1,7,-15,-30,0,0,4,-1,5,10,-8,-11,-1,4,22,-22};
constexpr int8_t f1_7[]={0,0,2,-1,0,0,-1,1,0,0,0,0,0,0,2,0,32,2,-1,-2,16,-16,-4,3,0,0,0,0,0,2,58,-9};
constexpr int8_t f2_0[]={-46,-26,0,0,4,-12,0,0,0,1,0,0,0,32,0,0,-29,-26,3,-37,-29,-5,-14,0,0,1,0,-2,0,8,0,0};
constexpr int8_t f2_1[]={0,-1,0,13,0,-16,0,-8,0,4,0,21,0,0,0,2,-15,-2,0,9,-3,2,0,0,-12,16,0,10,-8,0,0,1};
constexpr int8_t f2_2[]={-4,-2,0,6,0,0,0,0,5,15,0,8,0,0,0,0,-6,0,0,-2,3,-12,0,29,-7,0,0,8,-3,0,0,-1};
constexpr int8_t f3_0[]={-46,8,0,0,-32,-9,-32,-15,-35,5,0,0,-13,-1,1,4,0,19,-14,-27,0,0,1,1,0,11,6,-7,0,0,15,9};
constexpr int8_t f3_1[]={6,37,0,0,0,0,0,0,-17,2,-7,-11,-17,-23,-8,-5,-3,13,0,0,0,0,0,0,-16,2,1,-4,-7,-6,5,4};
constexpr int8_t f3_2[]={0,0,0,0,-13,-2,0,2,0,0,-16,0,-12,1,18,0,0,0,0,0,3,-8,0,4,0,0,-9,17,-3,2,9,2};
constexpr int8_t f3_3[]={-5,-12,23,-8,0,-5,0,-9,43,-14,3,-2,0,1,0,3,0,17,0,1,0,-4,0,2,0,0,0,24,0,0,0,1};
constexpr int8_t f3_4[]={33,-17,-25,-3,2,1,-5,-2,0,-3,0,-7,0,0,0,11,-6,-14,8,8,9,-1,-7,0,0,1,0,13,0,0,0,-1};
constexpr int8_t f3_5[]={5,10,-11,-4,0,0,0,0,0,0,-20,5,0,0,-2,0,0,-4,0,1,0,0,0,0,0,0,0,5,0,0,0,-1};
constexpr int8_t f4_0[]={19,0,38,-16,1,-8,15,14,21,19,6,-12,3,0,5,-5,5,-1,12,0,-2,-3,28,3,10,-3,25,5,3,-3,-1,-23};
constexpr int8_t f4_1[]={-26,-1,0,-12,0,15,0,-20,0,3,0,-6,0,46,0,-8,0,0,0,0,0,0,0,0,-5,1,0,5,0,89,0,-3};
constexpr int8_t f4_2[]={5,-6,0,0,11,-1,0,0,-11,-5,0,-4,4,1,18,10,-1,-9,0,0,7,-1,0,0,-23,11,2,11,-8,-2,-8,16};
constexpr int8_t f4_3[]={0,23,0,-12,0,-10,-7,2,0,0,0,0,0,0,0,8,0,0,0,0,0,-3,0,0,0,0,0,0,0,0,0,-7};
constexpr int8_t f4_4[]={0,-13,0,1,20,0,-12,0,0,3,0,-4,0,12,0,7,0,-19,0,0,0,1,0,1,0,12,0,12,0,-6,0,-19};
constexpr int8_t f4_5[]={-1,-9,34,-19,0,6,-7,-1,0,0,0,0,1,-18,35,-4,0,0,0,0,0,0,0,0,0,0,0,0,1,1,27,-3};
constexpr int8_t f4_6[]={0,0,0,0,0,1,0,0,0,0,0,0,0,6,0,-9,0,-1,0,9,-9,0,0,-1,0,-5,0,-1,0,-5,0,2};
constexpr int8_t f4_7[]={0,-2,-3,2,5,-3,-2,6,0,0,-5,-1,17,-1,10,2,23,15,-1,-1,0,0,1,0,-8,12,2,-8,-4,-9,5,-15};
constexpr int8_t f4_8[]={-5,0,-1,-5,-2,-7,4,0,-1,7,8,-13,1,-1,0,0,2,2,-15,-35,-9,-1,4,0,1,2,11,-8,0,0,-3,0};
constexpr int8_t f4_9[]={0,0,1,-1,0,1,4,-4,0,0,0,0,0,0,0,0,1,13,-2,0,-9,33,7,-7,4,-2,3,-5,-24,2,-13,9};
constexpr int8_t f5_0[]={3,0,0,0,-2,0,3,0,13,0,0,0,-36,0,96,0,7,-5,0,0,-8,12,18,-9,42,-24,0,0,-3,-2,10,-2};
constexpr int8_t f5_1[]={13,-4,-3,-16,0,-2,0,0,-13,3,21,8,5,-3,30,-13,3,-3,23,6,-8,8,11,39,-8,-3,-3,1,9,6,-10,6};
constexpr int8_t f5_2[]={17,0,3,0,0,0,26,0,-31,0,0,0,0,0,-25,0,-4,5,1,-3,0,0,15,-2,1,-6,2,-5,0,0,9,16};
constexpr int8_t f5_3[]={-1,3,2,-1,-13,-3,-14,6,5,17,-9,-3,-19,2,10,-4,-3,41,6,5,3,-15,-17,-6,-24,-26,-2,-5,-10,5,2,27};
constexpr int8_t f5_4[]={-9,-2,49,25,-1,0,-3,-7,-3,3,-1,3,-2,1,-7,0,-18,-6,45,-10,-2,4,2,10,-7,9,-9,-24,-3,-9,6,0};
constexpr int8_t f5_5[]={-1,-1,-6,1,1,1,4,-8,5,0,-28,4,3,8,5,13,1,4,10,0,-7,-4,15,7,0,-2,-26,-1,15,0,-22,-3};
constexpr int8_t f5_6[]={2,-2,0,0,0,0,0,0,1,2,-8,-3,-2,13,6,-27,31,-6,0,0,3,-3,0,0,-21,-17,51,-16,8,3,-10,-23};
constexpr int8_t f6_0[]={3,0,9,-4,-1,11,42,-22,0,-3,1,-15,4,-1,12,-15,-2,-4,3,-4,5,14,39,13,0,-14,24,-17,9,-4,33,-20};
constexpr int8_t f6_1[]={-14,-11,0,-2,-13,-7,6,0,0,0,0,-2,0,0,28,2,0,0,0,0,0,0,0,0,0,0,-34,16,0,0,-27,-14};
constexpr int8_t f6_2[]={12,0,-7,-23,-1,0,-3,-8,1,3,3,-1,-1,1,1,14,6,0,1,-21,0,0,0,-2,0,-3,1,-5,-8,11,3,-2};
constexpr int8_t f6_3[]={-20,-9,-3,-2,0,6,0,1,0,19,36,-1,0,6,0,-2,-6,1,-26,2,0,6,0,0,0,-2,0,-1,0,2,0,1};
constexpr int8_t f6_4[]={-6,-10,0,0,35,-10,0,0,0,0,0,0,-34,20,0,0,0,6,2,-6,10,0,-43,-28,0,-1,1,-1,-18,44,-16,-19};
constexpr int8_t f6_5[]={0,1,-2,-1,-6,-1,1,-7,-1,11,-9,2,-1,1,30,-11,0,0,0,0,0,0,0,0,-2,1,2,0,1,1,1,0};
constexpr int8_t f6_6[]={2,6,2,0,3,0,2,0,-11,-20,-12,0,-2,1,7,0,6,-4,1,0,-3,0,1,0,17,38,-8,0,0,6,6,0};
constexpr int8_t f6_7[]={-8,5,0,0,0,-9,0,0,0,1,0,-2,0,-1,0,29,-13,4,0,0,0,-1,0,0,-11,-2,0,-12,-8,1,0,31};
constexpr int8_t f6_8[]={-6,3,0,-7,0,1,0,-3,0,0,0,-6,0,-3,0,1,0,-3,-7,-1,0,-2,0,1,0,5,0,4,0,-3,0,1};
constexpr int8_t f7_0[]={21,6,0,0,-19,-19,0,0,1,-2,0,0,-15,-7,-12,1,0,0,0,0,0,0,0,0,2,-5,0,0,3,-5,21,2};
constexpr int8_t f7_1[]={0,0,0,0,-96,-5,0,0,0,11,0,0,31,-1,0,16,0,0,0,0,32,1,0,0,0,24,0,0,58,-2,53,32};
constexpr int8_t f7_2[]={0,2,0,0,0,-25,0,0,0,-4,0,0,0,40,0,0,12,-2,0,4,-1,-19,0,14,51,0,0,5,32,4,0,50};
constexpr int8_t f7_3[]={24,0,9,17,0,-13,2,-4,-38,-76,7,-23,-12,-50,-3,2,0,0,0,0,7,0,-7,-2,0,0,0,0,7,-3,-2,2};
constexpr int8_t f7_4[]={0,-26,-2,18,1,0,0,7,-20,0,1,48,3,0,-12,-3,3,0,-2,0,-5,0,2,1,0,0,-2,0,0,0,10,1};
constexpr int8_t f7_5[]={-9,1,2,-1,12,-9,4,0,3,3,-5,-17,19,1,7,-1,-28,-32,0,1,-9,2,0,-2,-12,6,0,-1,29,3,13,0};
constexpr int8_t f7_6[]={6,-27,-3,-1,-13,0,-24,-5,30,-23,7,9,-6,0,4,4,0,0,4,0,0,0,21,0,0,0,-1,-2,0,0,2,0};
constexpr int8_t f7_7[]={-31,0,18,1,0,-3,0,-3,0,-10,23,-10,0,18,0,24,0,0,0,0,0,1,0,-4,0,-37,0,59,0,-2,0,-9};
constexpr int8_t f7_8[]={10,0,-20,4,-23,24,0,-4,0,-7,0,8,0,0,0,0,-18,7,-17,17,0,-2,0,-34,0,0,0,2,0,3,0,-1};
constexpr int8_t f7_9[]={0,5,18,-37,36,0,-11,7,0,0,0,0,0,3,7,-20,-1,5,25,0,-21,1,0,0,0,0,0,0,0,1,-37,-20};
constexpr int8_t f7_10[]={1,0,9,0,-5,0,12,0,-20,0,0,0,-14,0,55,0,0,5,2,0,0,2,20,-16,-20,-2,-17,-5,-2,3,-22,21};
constexpr int8_t f7_11[]={8,0,0,2,-18,0,0,-3,0,-32,0,2,2,-9,0,1,-14,0,0,-9,-12,0,0,0,1,0,0,-21,1,29,0,0};
constexpr int8_t f8_0[]={21,0,2,0,6,0,-29,0,10,0,3,0,11,-19,-1,-25,0,0,0,0,0,0,0,0,0,0,0,0,-9,-20,-2,-11};
constexpr int8_t f8_1[]={8,0,-8,0,12,0,22,0,0,0,0,0,0,0,0,0,5,-15,-1,-16,-3,1,9,2,-5,0,-4,0,4,0,-3,0};
constexpr int8_t f8_2[]={2,3,2,10,8,-3,2,-2,11,-13,27,14,3,-9,-1,-4,2,-8,-3,1,2,-2,4,1,-16,-32,0,-8,-37,-16,12,-7};
constexpr int8_t f8_3[]={1,-6};
constexpr int8_t f9_0[]={0,0,13,25,1,6,4,6,28,11,6,-1,8,17,-15,10,-4,0,13,1,-11,2,-12,-10,16,25,7,-7,9,-9,49,-4};
constexpr int8_t f9_1[]={-1,-7,76,26,2,-16,63,-13,13,7,96,-3,-8,-10,15,-1,0,0,0,0,0,0,0,0,2,-2,21,-9,-14,-23,19,-8};
constexpr int8_t f9_2[]={19,0,0,0,0,5,61,-19,-4,-16,0,0,1,-3,-2,76,7,0,0,0,3,-6,-5,14,1,-43,0,0,0,3,36,4};
constexpr int8_t f9_3[]={-2,7,4,-5,4,-3,-3,3,-3,14,7,-12,-7,17,-5,12,4,2,6,-29,-7,2,2,0,7,-3,19,37,-3,22,-10,2};
constexpr int8_t f9_4[]={1,-5,22,-14,-5,4,-23,28,-3,-9,6,13,-1,7,-7,-3,5,-3,14,19,-1,0,10,11,2,-31,2,-10,3,-10,19,-22};
constexpr int8_t f9_5[]={-7,11,0,-1,0,0,23,-28,-10,13,0,-2,0,0,2,-14,9,12,-4,-22,0,0,-2,-30,-22,0,-1,0,0,0,0,24};
constexpr int8_t f9_6[]={1,-1,33,-9,0,8,0,-6,0,0,0,0,0,0,0,0,0,4,0,82,-8,13,77,-7,2,0,-1,-13,-22,-7,-3,28};
constexpr int8_t f9_7[]={1,2,16,-10,0,0,0,0,-1,-2,-31,40,4,0,-16,-4,1,-3,-12,-1,0,0,0,0,0,2,-21,36,8,-3,0,-1};
constexpr int8_t f9_8[]={-2,0,5,-2,0,0,0,0,2,0,-3,0,0,0,0,0,2,0,-4,-7,-21,0,19,5,19,0,5,-5,-5,0,10,-20};
constexpr int8_t f9_9[]={-4,11,3,0,0,0,0,0,11,-27,7,-6,0,0,0,0,-5,-1,6,-3,1,-2,16,0,2,19,1,5,-4,1,8,5};
constexpr int8_t f9_10[]={5,-2,1,13,-6,7,7,-7,-2,1,-6,3,0,1,2,0,0,-1,0,3,0,0,0,1,0,12,0,4,0,-2,0,-1};
constexpr int8_t f10_0[]={0,0,0,6,0,0,0,-1,10,-8,-18,-11,0,1,-3,1,0,0,0,4,0,0,0,5,7,-7,-6,-3,-2,-1,-5,0};
constexpr int8_t f10_1[]={0,0,-2,13,0,0,0,0,-2,0,0,3,0,0,0,0,-9,0,1,6,-17,0,-3,-2,-3,0,-1,3,-12,0,3,-2};
constexpr int8_t f10_2[]={-18,-2,22,3,2,-2,-10,4,59,-14,47,3,15,12,-10,-3,11,1,-32,-3,1,-2,-1,1,35,1,29,0,29,-1,1,1};
constexpr int8_t f10_3[]={0,0,0,0,-2,-5,1,1,0,0,0,0,0,16,2,0,3,-2,-7,1,-1,0,-6,1,-6,0,-5,4,-10,0,-2,0};
constexpr int8_t f10_4[]={-1,6,1,-24,3,0,-6,-54,-2,9,-1,3,-1,-10,2,2,0,0,0,3,0,0,0,11,0,0,-1,1,0,0,1,-1};
constexpr int8_t f10_5[]={0,-1,-2,7,25,1,-13,4,-1,0,-7,-2,2,10,-3,31,0,7,0,-21,0,-4,0,4,0,0,0,6,0,0,0,-4};
constexpr int8_t f11_0[]={0,4,0,-5,96,5,0,-25,0,0,0,0,4,96,0,29,0,-35,0,-29,0,4,0,-16,0,-15,0,1,0,0,0,0};
constexpr int8_t f11_1[]={30,3,13,-6,0,33,0,-22,0,-10,0,-25,0,20,0,-7,51,25,29,17,0,26,0,0,0,-14,0,-14,0,0,0,0};
constexpr int8_t f11_2[]={16,4,0,-1,48,3,0,-6,0,-31,0,-8,0,-1,0,-10,0,8,0,-20,0,40,0,-28,0,-11,0,-11,0,19,0,1};
constexpr int8_t f11_3[]={33,1,5,-6,-7,8,0,21,0,10,0,6,0,-4,0,25,11,0,0,0,0,-1,0,0,0,2,0,0,0,-4,0,0};
constexpr int8_t f11_4[]={3,-14,1,2,0,6,0,-20,0,-12,0,-8,0,7,0,2,-8,-19,18,0,0,5,0,-3,0,4,0,6,0,9,0,-1};
constexpr int8_t f13_0[]={0,4,-2,-11,0,0,0,0,0,0,-2,-20,0,0,0,0,1,71,0,-24,-1,4,-6,-6,0,0,-1,5,0,0,-23,-16};
constexpr int8_t f13_1[]={0,1,0,-6,0,0,0,0,0,0,-1,-4,0,0,0,0,0,18,-4,-4,0,2,-3,-4,0,0,1,-26,0,0,-6,-2};
constexpr int8_t f13_2[]={0,-2,0,0,0,0,0,0,0,-1,0,0,0,-2,0,0,0,-1,0,-6,0,0,0,0,1,-27,-1,17,-2,1,-10,-6};
constexpr int8_t f13_3[]={0,0,2,-1,0,0,0,0,0,0,0,0,0,0,0,0,1,-3,8,-4,0,0,0,0,-3,0,0,0,0,-1,2,-1};
constexpr int8_t f13_4[]={1,-2,0,0,-4,-2,1,-2,-6,-1,0,0,-31,8,8,-2,0,-1,0,0,0,-1,0,-1,0,-5,0,0,0,-23,0,1};
constexpr int8_t f13_5[]={0,-1,0,0,-2,-1,1,-1,0,-1,0,0,0,1,0,0,-3,0,0,0,-26,-2,3,0,0,-7,0,0,0,3,0,-4};
constexpr int8_t f14_0[]={-84,-1,0,0,-57,24,0,0,0,-3,0,0,0,1,0,0,0,0,0,0,-83,4,-80,-7,0,0,0,0,0,1,0,-5};
constexpr int8_t f14_1[]={-60,0,0,0,0,11,0,0,-60,-2,0,0,0,-5,0,0,-62,4,-63,-2,0,-6,0,-6,-56,-14,-61,-2,0,3,0,4};
constexpr int8_t f14_2[]={-58,1,0,-3,-56,-1,24,0,0,2,0,-9,0,30,0,0,0,0,0,-12,0,0,0,5,0,0,0,3,0,0,0,0};
constexpr int8_t f14_3[]={-26,-1,0,-2,-24,3,0,0,0,12,0,1,0,-4,0,-3,-53,1,20,1,-53,2,-6,2,0,-8,0,3,0,-5,0,-5};
constexpr int8_t f14_4[]={-29,1,0,-2,-46,3,0,-1,-9,0,0,-9,-47,0,0,-4,0,-1,0,2,0,12,0,-6,0,-1,0,-1,0,1,0,0};
constexpr int8_t f14_5[]={-48,1,0,-5,0,-1,31,3,0,0,0,0,-43,2,-6,-1,0,0,0,0,0,0,0,0,0,0,0,0,0,-3,0,0};
constexpr int8_t f14_6[]={-14,0,-22,-5,0,-2,0,14,-34,-1,44,0,0,7,0,2,-24,-1,0,-2,0,4,0,0,-45,4,-4,0,0,1,0,0};
constexpr int8_t f14_7[]={0,3,0,3,0,0,0,-10,0,-27,0,-9,0,0,0,4,-38,0,15,0,-13,0,-3,1,-38,1,0,-1,-21,-13,-3,7};
constexpr int8_t f14_8[]={-29,0,9,-1,0,1,0,0,-39,1,-3,1,0,-2,0,0,0,0,0,6,0,5,0,-3,0,0,0,-1,0,0,0,1};
constexpr int8_t f14_9[]={-14,-1,0,-23,-33,0,0,3,-4,0,-23,0,-24,0,22,0,0,0,0,0,0,0,0,-1,0,0,0,2,0,0,0,0};
constexpr int8_t f14_10[]={-36,0,1,0};
constexpr int8_t f14_11[]={-20,0};
constexpr int8_t f15_0[]={-1,-1,-21,0,-3,0,50,-2,3,15,-1,0,-4,24,-2,0,-13,0,-21,0,8,0,46,0,-21,0,-9,0,-7,0,48,0};
constexpr int8_t f15_1[]={21,-1,0,-9,0,0,0,4,0,0,0,16,0,1,0,-6,-32,-5,0,7,0,-1,0,-3,0,-20,0,-2,0,25,0,73};
constexpr int8_t f15_2[]={-58,0,20,-33,2,20,1,-2,0,0,-1,0,0,0,-1,0,0,0,2,-37,7,25,-5,6,0,0,0,0,0,0,0,8};
constexpr int8_t f15_3[]={14,0,0,0,0,-27,0,4,0,0,0,0,0,5,0,27,-32,3,0,0,0,33,-27,85,0,-2,0,0,0,1,0,9};
constexpr int8_t f15_4[]={0,8,0,2,-9,1,4,-16,0,10,0,-13,-2,5,3,1,0,0,11,0,0,0,1,0,0,0,-16,0,0,0,-1,0};
constexpr int8_t f15_5[]={-34,1,0,0,0,-24,0,0,6,0,0,7,0,-1,0,0,0,0,0,0,0,0,0,0,1,-2,-28,10,0,5,0,-15};
constexpr int8_t f15_6[]={8,0,0,0,0,0,0,0,0,1,0,0,-2,-2,2,1,-35,0,0,0,-5,0,-1,0,0,-1,0,0,-2,6,1,10};
constexpr int8_t f16_0[]={-8,0,-6,0,-4,0,1,0,1,4,-6,-15,2,-2,5,-4,7,0,-9,0,-4,0,-1,0,8,-1,1,-15,10,-1,9,-12};
constexpr int8_t f16_1[]={7,2,-23,-36,1,-2,1,-5,-3,-12,-38,8,4,1,1,-3,-16,-6,-5,-28,3,-3,2,-6,16,-17,-2,-20,4,2,-8,-7};
constexpr int8_t f16_2[]={-24,-14,15,-5,1,1,-21,0,4,-2,-4,-12,1,0,1,-3,2,-14,-12,-26,9,11,3,-30,-1,8,6,-9,0,-1,1,-4};
constexpr int8_t f16_3[]={5,10,0,0,-2,-13,0,-20,-2,-4,0,0,1,0,1,-2,3,-10,0,0,-33,-2,-11,-14,-1,1,0,0,1,1,-1,-2};
constexpr int8_t f17_0[]={6,5,-3,-1,-12,2,-3,-3,-6,35,-3,-9,5,0,8,8,-6,18,-13,-7,-23,-18,-13,-21,-14,-4,47,33,-9,4,-3,4};
constexpr int8_t f17_1[]={-14,-1,-30,19,48,2,-1,-11,-13,-11,-15,-21,19,-2,0,-17,-11,0,-28,15,-35,3,0,21,-1,5,-6,21,1,-15,-2,1};
constexpr int8_t f17_2[]={14,-6,0,4,11,0,-22,-9,0,0,-18,-5,0,0,1,-4,0,0,0,0,0,20,-2,-4,0,0,0,0,0,0,6,12};
constexpr int8_t f17_3[]={7,13,-5,10,25,-16,0,-4,-30,-25,-3,1,-9,-7,2,2,7,-2,-4,-4,33,-5,13,4,10,3,-2,2,-14,-19,-2,-4};
constexpr int8_t f17_4[]={-1,-3,0,0,8,-1,0,0,-2,44,0,-24,0,4,0,26,5,0,0,0,11,-1,0,0,-6,-18,0,96,-6,6,0,5};
constexpr int8_t f17_5[]={1,9,-8,-7,6,-28,-17,6,0,0,0,0,0,0,0,0,0,-4,0,7,0,-26,0,-26,0,0,0,-4,0,-2,0,5};
constexpr int8_t f17_6[]={-8,0,0,1,7,-9,9,2,23,0,0,-2,-1,-7,1,1,25,0,0,-13,-7,20,96,6,30,0,0,1,6,-13,-16,-1};
constexpr int8_t f17_7[]={14,-16,-13,18,-39,60,-12,-9,3,4,-9,1,-4,-35,5,20,0,6,0,0,0,25,0,0,0,-4,0,1,0,4,0,0};
constexpr int8_t f17_8[]={0,-18,0,-1,-2,12,0,0,-13,37,0,1,-4,14,0,-1,3,3,0,3,-6,33,0,0,33,-19,0,5,7,-19,0,1};
constexpr int8_t f17_9[]={-14,-1,7,-1,0,18,0,9,0,-11,0,4,0,46,14,-4,-8,5,8,0,0,-19,0,-6,0,2,0,0,0,25,-15,-1};
constexpr int8_t f17_10[]={-10,9,-17,-3,-7,2,14,7,-16,34,0,12,-15,-12,-2,1,-42,-11,-18,3,-8,1,16,-2,16,-6,2,-4,7,3,1,-2};
constexpr int8_t f17_11[]={-1,0,-15,0,0,0,-1,12,9,0,0,0,-2,2,2,-8,-8,0,-26,0,3,-10,20,16,7,36,-14,-5,-5,12,-3,-4};
constexpr int8_t f18_0[]={47,35,9,-10,0,0,-6,1,0,0,-20,-37,0,0,-1,17,0,0,0,0,0,0,0,0,0,0,5,-16,0,0,-25,-5};
constexpr int8_t f18_1[]={0,0,0,-2,0,-6,0,-48,10,7,-5,13,-2,-13,-8,-16,1,-36,-17,-46,13,-4,-57,-8,31,-1,30,24,12,-13,0,-4};
constexpr int8_t f18_2[]={0,-9,0,-31,-66,26,0,3,0,-2,0,1,-9,5,0,4,0,0,0,-12,-12,14,0,-4,0,0,0,16,-8,7,0,-11};
constexpr int8_t f18_3[]={-5,0,0,-10,0,0,0,0,3,0,26,-8,7,0,0,0,-13,0,0,23,0,0,0,0,-12,0,13,-6,8,0,0,2};
constexpr int8_t f18_4[]={0,0,0,-16,0,-5,2,8,0,0,0,-2,0,-33,22,-1,0,0,0,0,0,0,0,-13,0,0,0,0,0,0,0,2};
constexpr int8_t f18_5[]={0,0,-14,0,-7,0,-15,5,0,0,0,0,-11,0,0,0,-7,0,0,0,0,0,13,-5,0,0,-32,0,-33,0,34,0};
constexpr int8_t f18_6[]={-6,-23,28,-10,12,3,30,-5,0,-2,0,15,0,0,0,6,0,0,0,8,17,3,-3,7,0,-10,0,17,0,-6,0,-3};
constexpr int8_t f18_7[]={1,-5,0,-9,7,-39,0,3,2,1,7,11,4,-10,0,-11,4,2,5,-4,26,-2,-17,21,-7,-43,-7,4,30,-30,-33,-12};
constexpr int8_t f19_0[]={-28,-6,-6,-34,-17,-52,-2,-12,0,0,5,7,0,0,0,-62,-18,-25,-3,-32,-3,-34,3,4,0,0,-3,6,0,0,0,-36};
constexpr int8_t f19_1[]={15,-8,-11,4,11,1,0,-1,-4,-2,0,-35,-26,0,0,-15,0,3,0,-9,0,1,0,-21,0,-3,0,-27,0,1,0,4};
constexpr int8_t f19_2[]={-17,5,0,0,10,28,0,0,5,-4,-9,-8,-15,-2,-19,15,-11,1,0,0,66,-5,0,0,-9,1,-8,1,5,3,-11,10};
constexpr int8_t f19_3[]={-4,30,0,0,33,-95,2,-34,1,-10,0,0,-11,-41,-3,0,-5,0,0,0,0,0,-9,14,0,-16,0,0,0,0,2,9};
constexpr int8_t f19_4[]={-30,-5,9,-1,0,-2,0,-9,18,2,4,0,-1,-11,-10,1,12,7,-12,-2,0,-2,0,-3,3,-2,7,0,6,-1,-3,2};
constexpr int8_t f19_5[]={-5,0,11,0,-2,0,-8,0,0,0,-1,0,3,0,1,0,-1,0,-3,-13,-4,4,0,0,5,-5,1,8,3,2,-5,-3};
constexpr int8_t f19_6[]={-1,0,-5,55,0,-22,2,-5,5,25,0,-3,-1,14,1,-1,4,0,3,-3,7,-8,-10,16,-6,0,-4,16,0,31,12,-4};
constexpr int8_t f19_7[]={-8,21,-3,1,-2,-14,1,-20,0,0,0,0,0,0,0,0,2,1,1,-1,13,-13,-4,5,-1,1,0,2,1,-2,-1,13};
constexpr int8_t f19_8[]={0,-9,0,-6,5,-6,-10,5,-3,-1,20,0,3,0,4,0,1,0,20,-1,15,-1,-26,-1,5,-1,-16,3,5,0,16,-4};
constexpr int8_t f19_9[]={-1,-31,0,-4,0,0,1,-13,-4,0,4,0,0,0,-15,0,0,0,-1,22,0,0,0,-9,0,0,1,-24,0,0,-1,21};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!(memory.tick!=0)) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f0_0[(unsigned((q21<=818))<<0) | (unsigned((q35<=2075))<<1) | (unsigned((raw<=205))<<2) | (unsigned((q16<=25))<<3) | (unsigned((q35<=2053))<<4)];
    d+=f0_1[(unsigned((q21<=818))<<0) | (unsigned((q35<=2075))<<1) | (unsigned((c<=7))<<2) | (unsigned((raw<=224))<<3) | (unsigned((q35<=2062))<<4)];
    d+=f0_2[(unsigned((q16<=30))<<0) | (unsigned((q35<=2062))<<1) | (unsigned((c<=1))<<2) | (unsigned((raw<=97))<<3) | (unsigned((q35<=2075))<<4)];
    d+=f0_3[(unsigned((q35<=3355))<<0) | (unsigned((raw<=350))<<1) | (unsigned((q21<=818))<<2) | (unsigned((raw<=97))<<3) | (unsigned((q16<=25))<<4)];
    d+=f0_4[(unsigned((q35<=2053))<<0) | (unsigned((q16<=25))<<1) | (unsigned((raw<=439))<<2) | (unsigned((c<=5))<<3) | (unsigned((q21<=818))<<4)];
    d+=f0_5[(unsigned((q35<=3355))<<0) | (unsigned((c<=1))<<1) | (unsigned((raw<=224))<<2) | (unsigned((raw<=350))<<3) | (unsigned((raw<=268))<<4)];
    d+=f0_6[(unsigned((q35<=2062))<<0) | (unsigned((q16<=30))<<1) | (unsigned((c<=6))<<2) | (unsigned((raw<=268))<<3) | (unsigned((q35<=2053))<<4)];
    d+=f0_7[(unsigned((q21<=818))<<0) | (unsigned((raw<=391))<<1) | (unsigned((c<=7))<<2) | (unsigned((q35<=2053))<<3) | (unsigned((raw<=439))<<4)];
    d+=f0_8[(unsigned((q16<=25))<<0) | (unsigned((raw<=462))<<1) | (unsigned((q35<=2053))<<2) | (unsigned((raw<=224))<<3) | (unsigned((raw<=268))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f1_0[(unsigned((q23<=3))<<0) | (unsigned((q34<=901))<<1) | (unsigned((q20<=14))<<2) | (unsigned((c<=15))<<3) | (unsigned((q35<=2042))<<4)];
    d+=f1_1[(unsigned((q23<=3))<<0) | (unsigned((q24<=2557))<<1) | (unsigned((q35<=2047))<<2) | (unsigned((raw<=103))<<3) | (unsigned((c<=14))<<4)];
    d+=f1_2[(unsigned((q23<=3))<<0) | (unsigned((raw<=332))<<1) | (unsigned((q24<=37))<<2) | (unsigned((q35<=2037))<<3) | (unsigned((raw<=220))<<4)];
    d+=f1_3[(unsigned((q20<=10))<<0) | (unsigned((q24<=2557))<<1) | (unsigned((q16<=38))<<2) | (unsigned((q16<=36))<<3) | (unsigned((q20<=14))<<4)];
    d+=f1_4[(unsigned((q20<=28))<<0) | (unsigned((raw<=204))<<1) | (unsigned((c<=13))<<2) | (unsigned((q35<=2042))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_5[(unsigned((q20<=28))<<0) | (unsigned((q24<=37))<<1) | (unsigned((raw<=332))<<2) | (unsigned((c<=17))<<3) | (unsigned((q35<=2037))<<4)];
    d+=f1_6[(unsigned((q20<=10))<<0) | (unsigned((c<=12))<<1) | (unsigned((q35<=2042))<<2) | (unsigned((raw<=220))<<3) | (unsigned((q16<=38))<<4)];
    d+=f1_7[(unsigned((q16<=36))<<0) | (unsigned((q34<=901))<<1) | (unsigned((q24<=2557))<<2) | (unsigned((q24<=37))<<3) | (unsigned((raw<=131))<<4)];
    return finish(raw,d);
  }
  case 2: {
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    int d=0;
    d+=f2_0[(unsigned((q20<=2671))<<0) | (unsigned((raw<=298))<<1) | (unsigned((c<=26))<<2) | (unsigned((q20<=2603))<<3) | (unsigned((raw<=401))<<4)];
    d+=f2_1[(unsigned((q20<=2671))<<0) | (unsigned((q20<=39))<<1) | (unsigned((raw<=362))<<2) | (unsigned((c<=26))<<3) | (unsigned((q24<=266))<<4)];
    d+=f2_2[(unsigned((q20<=2671))<<0) | (unsigned((q20<=39))<<1) | (unsigned((raw<=298))<<2) | (unsigned((c<=26))<<3) | (unsigned((raw<=401))<<4)];
    return finish(raw,d);
  }
  case 3: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q32=uint16_t(p.last);
    int d=0;
    d+=f3_0[(unsigned((q24<=143))<<0) | (unsigned((c<=28))<<1) | (unsigned((q20<=55))<<2) | (unsigned((raw<=413))<<3) | (unsigned((q16<=143))<<4)];
    d+=f3_1[(unsigned((q24<=143))<<0) | (unsigned((c<=28))<<1) | (unsigned((q20<=54))<<2) | (unsigned((q16<=245))<<3) | (unsigned((raw<=443))<<4)];
    d+=f3_2[(unsigned((q32<=208))<<0) | (unsigned((q16<=143))<<1) | (unsigned((q20<=143))<<2) | (unsigned((q24<=143))<<3) | (unsigned((raw<=376))<<4)];
    d+=f3_3[(unsigned((q16<=245))<<0) | (unsigned((raw<=420))<<1) | (unsigned((c<=29))<<2) | (unsigned((q32<=208))<<3) | (unsigned((q16<=192))<<4)];
    d+=f3_4[(unsigned((q16<=245))<<0) | (unsigned((raw<=268))<<1) | (unsigned((q24<=143))<<2) | (unsigned((c<=29))<<3) | (unsigned((q32<=148))<<4)];
    d+=f3_5[(unsigned((q20<=143))<<0) | (unsigned((raw<=462))<<1) | (unsigned((raw<=354))<<2) | (unsigned((raw<=376))<<3) | (unsigned((c<=29))<<4)];
    return finish(raw,d);
  }
  case 4: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q18=uint16_t(q16?1+families[q17-1]:0);
    const uint16_t q19=uint16_t(q16?1+2*(q17==(c)+1)+(q16&1):0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q22=uint16_t(q20?1+families[q21-1]:0);
    const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q32=uint16_t(p.last);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q38=uint16_t(uint16_t(q18+22*q22));
    int d=0;
    d+=f4_0[(unsigned((q33<=2))<<0) | (unsigned((raw<=206))<<1) | (unsigned((q16<=1350))<<2) | (unsigned((q28<=78))<<3) | (unsigned((q34<=493))<<4)];
    d+=f4_1[(unsigned((q28<=2690))<<0) | (unsigned((q33<=0))<<1) | (unsigned((q16<=64))<<2) | (unsigned((raw<=283))<<3) | (unsigned((raw<=203))<<4)];
    d+=f4_2[(unsigned((q23<=1))<<0) | (unsigned((q20<=78))<<1) | (unsigned((raw<=307))<<2) | (unsigned((q38<=145))<<3) | (unsigned((q28<=78))<<4)];
    d+=f4_3[(unsigned((q20<=2690))<<0) | (unsigned((raw<=439))<<1) | (unsigned((q28<=2690))<<2) | (unsigned((raw<=111))<<3) | (unsigned((q23<=1))<<4)];
    d+=f4_4[(unsigned((q24<=2690))<<0) | (unsigned((q34<=493))<<1) | (unsigned((q16<=2638))<<2) | (unsigned((raw<=111))<<3) | (unsigned((q28<=78))<<4)];
    d+=f4_5[(unsigned((q33<=0))<<0) | (unsigned((q16<=64))<<1) | (unsigned((raw<=307))<<2) | (unsigned((raw<=276))<<3) | (unsigned((raw<=259))<<4)];
    d+=f4_6[(unsigned((q20<=2690))<<0) | (unsigned((raw<=283))<<1) | (unsigned((q19<=2))<<2) | (unsigned((q33<=0))<<3) | (unsigned((q16<=1350))<<4)];
    d+=f4_7[(unsigned((q23<=1))<<0) | (unsigned((q38<=145))<<1) | (unsigned((q24<=112))<<2) | (unsigned((q34<=412))<<3) | (unsigned((q16<=70))<<4)];
    d+=f4_8[(unsigned((q20<=78))<<0) | (unsigned((q32<=53))<<1) | (unsigned((q33<=2))<<2) | (unsigned((raw<=312))<<3) | (unsigned((q28<=78))<<4)];
    d+=f4_9[(unsigned((q16<=1350))<<0) | (unsigned((q32<=53))<<1) | (unsigned((raw<=203))<<2) | (unsigned((q33<=0))<<3) | (unsigned((q33<=1))<<4)];
    return finish(raw,d);
  }
  case 5: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q22=uint16_t(q20?1+families[q21-1]:0);
    const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q37=uint16_t(uint16_t(q22==g+1));
    int d=0;
    d+=f5_0[(unsigned((q24<=58))<<0) | (unsigned((c<=47))<<1) | (unsigned((c<=59))<<2) | (unsigned((raw<=3))<<3) | (unsigned((q24<=61))<<4)];
    d+=f5_1[(unsigned((q34<=763))<<0) | (unsigned((raw<=39))<<1) | (unsigned((q16<=101))<<2) | (unsigned((q20<=118))<<3) | (unsigned((q37<=0))<<4)];
    d+=f5_2[(unsigned((q24<=58))<<0) | (unsigned((raw<=177))<<1) | (unsigned((raw<=19))<<2) | (unsigned((c<=55))<<3) | (unsigned((q23<=2))<<4)];
    d+=f5_3[(unsigned((q28<=123))<<0) | (unsigned((c<=59))<<1) | (unsigned((q24<=58))<<2) | (unsigned((q16<=62))<<3) | (unsigned((raw<=19))<<4)];
    d+=f5_4[(unsigned((q34<=763))<<0) | (unsigned((raw<=48))<<1) | (unsigned((q20<=249))<<2) | (unsigned((c<=55))<<3) | (unsigned((q16<=62))<<4)];
    d+=f5_5[(unsigned((q37<=0))<<0) | (unsigned((q24<=61))<<1) | (unsigned((q34<=373))<<2) | (unsigned((c<=47))<<3) | (unsigned((q28<=63))<<4)];
    d+=f5_6[(unsigned((q23<=1))<<0) | (unsigned((raw<=10))<<1) | (unsigned((q34<=763))<<2) | (unsigned((raw<=39))<<3) | (unsigned((q16<=58))<<4)];
    return finish(raw,d);
  }
  case 6: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f6_0[(unsigned((q20<=39))<<0) | (unsigned((c<=70))<<1) | (unsigned((raw<=33))<<2) | (unsigned((q24<=2552))<<3) | (unsigned((q33<=0))<<4)];
    d+=f6_1[(unsigned((q20<=2601))<<0) | (unsigned((q24<=2694))<<1) | (unsigned((q34<=583))<<2) | (unsigned((raw<=47))<<3) | (unsigned((raw<=10))<<4)];
    d+=f6_2[(unsigned((q20<=39))<<0) | (unsigned((c<=89))<<1) | (unsigned((q34<=440))<<2) | (unsigned((raw<=254))<<3) | (unsigned((q24<=2552))<<4)];
    d+=f6_3[(unsigned((q24<=2694))<<0) | (unsigned((q20<=2601))<<1) | (unsigned((q24<=2552))<<2) | (unsigned((q33<=0))<<3) | (unsigned((raw<=278))<<4)];
    d+=f6_4[(unsigned((q20<=39))<<0) | (unsigned((c<=70))<<1) | (unsigned((raw<=10))<<2) | (unsigned((q34<=583))<<3) | (unsigned((q35<=2046))<<4)];
    d+=f6_5[(unsigned((q35<=2046))<<0) | (unsigned((q20<=163))<<1) | (unsigned((q34<=440))<<2) | (unsigned((c<=89))<<3) | (unsigned((c<=86))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f6_6[(unsigned((q34<=440))<<0) | (unsigned((raw<=47))<<1) | (unsigned((q20<=2601))<<2) | (unsigned((c<=72))<<3) | (unsigned((q24<=2552))<<4)];
    d+=f6_7[(unsigned((q24<=2694))<<0) | (unsigned((raw<=10))<<1) | (unsigned((q21<=100))<<2) | (unsigned((raw<=278))<<3) | (unsigned((q16<=192))<<4)];
    d+=f6_8[(unsigned((q24<=2694))<<0) | (unsigned((c<=86))<<1) | (unsigned((q24<=2552))<<2) | (unsigned((q33<=0))<<3) | (unsigned((q20<=163))<<4)];
    return finish(raw,d);
  }
  case 7: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q19=uint16_t(q16?1+2*(q17==(c)+1)+(q16&1):0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q32=uint16_t(p.last);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f7_0[(unsigned((q34<=726))<<0) | (unsigned((q33<=0))<<1) | (unsigned((q33<=10))<<2) | (unsigned((c<=149))<<3) | (unsigned((q20<=143))<<4)];
    d+=f7_1[(unsigned((q16<=2692))<<0) | (unsigned((raw<=16))<<1) | (unsigned((q19<=3))<<2) | (unsigned((raw<=321))<<3) | (unsigned((q32<=218))<<4)];
    d+=f7_2[(unsigned((q16<=2692))<<0) | (unsigned((c<=114))<<1) | (unsigned((q39<=8))<<2) | (unsigned((raw<=223))<<3) | (unsigned((q33<=11))<<4)];
    d+=f7_3[(unsigned((q28<=142))<<0) | (unsigned((q24<=2590))<<1) | (unsigned((c<=156))<<2) | (unsigned((q33<=11))<<3) | (unsigned((q20<=240))<<4)];
    d+=f7_4[(unsigned((q33<=0))<<0) | (unsigned((q23<=1))<<1) | (unsigned((q28<=189))<<2) | (unsigned((c<=117))<<3) | (unsigned((q16<=224))<<4)];
    d+=f7_5[(unsigned((q16<=300))<<0) | (unsigned((q24<=2590))<<1) | (unsigned((raw<=321))<<2) | (unsigned((q20<=240))<<3) | (unsigned((q33<=11))<<4)];
    d+=f7_6[(unsigned((q20<=307))<<0) | (unsigned((c<=156))<<1) | (unsigned((q33<=6))<<2) | (unsigned((q32<=218))<<3) | (unsigned((c<=148))<<4)];
    d+=f7_7[(unsigned((q16<=2692))<<0) | (unsigned((q32<=218))<<1) | (unsigned((c<=128))<<2) | (unsigned((q39<=8))<<3) | (unsigned((q20<=143))<<4)];
    d+=f7_8[(unsigned((q16<=2590))<<0) | (unsigned((q20<=236))<<1) | (unsigned((c<=148))<<2) | (unsigned((q16<=300))<<3) | (unsigned((q32<=218))<<4)];
    d+=f7_9[(unsigned((q33<=0))<<0) | (unsigned((q34<=136))<<1) | (unsigned((q28<=189))<<2) | (unsigned((q28<=142))<<3) | (unsigned((c<=128))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f7_10[(unsigned((q33<=0))<<0) | (unsigned((raw<=19))<<1) | (unsigned((q32<=325))<<2) | (unsigned((c<=117))<<3) | (unsigned((q33<=11))<<4)];
    d+=f7_11[(unsigned((q20<=240))<<0) | (unsigned((q20<=236))<<1) | (unsigned((q24<=300))<<2) | (unsigned((q34<=726))<<3) | (unsigned((q28<=142))<<4)];
    return finish(raw,d);
  }
  case 8: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q32=uint16_t(p.last);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f8_0[(unsigned((q28<=312))<<0) | (unsigned((q39<=12))<<1) | (unsigned((q28<=2520))<<2) | (unsigned((q24<=2523))<<3) | (unsigned((q32<=67))<<4)];
    d+=f8_1[(unsigned((q28<=301))<<0) | (unsigned((q39<=12))<<1) | (unsigned((raw<=132))<<2) | (unsigned((q32<=67))<<3) | (unsigned((q24<=2523))<<4)];
    d+=f8_2[(unsigned((q28<=2520))<<0) | (unsigned((q24<=2523))<<1) | (unsigned((q33<=11))<<2) | (unsigned((q39<=12))<<3) | (unsigned((q34<=596))<<4)];
    d+=f8_3[(unsigned((q28<=301))<<0)];
    return finish(raw,d);
  }
  case 9: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q18=uint16_t(q16?1+families[q17-1]:0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q22=uint16_t(q20?1+families[q21-1]:0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    const uint16_t q38=uint16_t(uint16_t(q18+22*q22));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f9_0[(unsigned((q16<=198))<<0) | (unsigned((q38<=161))<<1) | (unsigned((q33<=8))<<2) | (unsigned((c<=169))<<3) | (unsigned((q28<=96))<<4)];
    d+=f9_1[(unsigned((q39<=12))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q33<=1))<<2) | (unsigned((q28<=147))<<3) | (unsigned((q28<=96))<<4)];
    d+=f9_2[(unsigned((q20<=154))<<0) | (unsigned((raw<=3))<<1) | (unsigned((raw<=419))<<2) | (unsigned((q16<=346))<<3) | (unsigned((q33<=4))<<4)];
    d+=f9_3[(unsigned((q16<=198))<<0) | (unsigned((q20<=154))<<1) | (unsigned((raw<=204))<<2) | (unsigned((q39<=13))<<3) | (unsigned((q28<=147))<<4)];
    d+=f9_4[(unsigned((q33<=1))<<0) | (unsigned((raw<=13))<<1) | (unsigned((q20<=339))<<2) | (unsigned((q28<=147))<<3) | (unsigned((c<=171))<<4)];
    d+=f9_5[(unsigned((q39<=12))<<0) | (unsigned((raw<=491))<<1) | (unsigned((raw<=13))<<2) | (unsigned((q16<=346))<<3) | (unsigned((q28<=96))<<4)];
    d+=f9_6[(unsigned((q33<=8))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q16<=162))<<2) | (unsigned((q28<=96))<<3) | (unsigned((q28<=147))<<4)];
    d+=f9_7[(unsigned((q24<=237))<<0) | (unsigned((raw<=3))<<1) | (unsigned((q20<=154))<<2) | (unsigned((q20<=339))<<3) | (unsigned((q33<=4))<<4)];
    d+=f9_8[(unsigned((q33<=1))<<0) | (unsigned((q33<=4))<<1) | (unsigned((q16<=162))<<2) | (unsigned((raw<=204))<<3) | (unsigned((q16<=198))<<4)];
    d+=f9_9[(unsigned((q38<=161))<<0) | (unsigned((c<=169))<<1) | (unsigned((raw<=310))<<2) | (unsigned((q28<=147))<<3) | (unsigned((raw<=376))<<4)];
    d+=f9_10[(unsigned((q33<=8))<<0) | (unsigned((q38<=161))<<1) | (unsigned((q24<=237))<<2) | (unsigned((q35<=1977))<<3) | (unsigned((q33<=4))<<4)];
    return finish(raw,d);
  }
  case 10: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q19=uint16_t(q16?1+2*(q17==(c)+1)+(q16&1):0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f10_0[(unsigned((q19<=3))<<0) | (unsigned((raw<=407))<<1) | (unsigned((q33<=13))<<2) | (unsigned((q34<=632))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_1[(unsigned((q35<=2006))<<0) | (unsigned((q19<=3))<<1) | (unsigned((raw<=178))<<2) | (unsigned((c<=761))<<3) | (unsigned((raw<=281))<<4)];
    d+=f10_2[(unsigned((q34<=632))<<0) | (unsigned((q19<=1))<<1) | (unsigned((raw<=329))<<2) | (unsigned((q35<=2012))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_3[(unsigned((q33<=13))<<0) | (unsigned((raw<=281))<<1) | (unsigned((q19<=3))<<2) | (unsigned((c<=716))<<3) | (unsigned((q34<=632))<<4)];
    d+=f10_4[(unsigned((q35<=2006))<<0) | (unsigned((raw<=407))<<1) | (unsigned((c<=716))<<2) | (unsigned((q19<=1))<<3) | (unsigned((raw<=362))<<4)];
    d+=f10_5[(unsigned((q33<=13))<<0) | (unsigned((raw<=178))<<1) | (unsigned((q35<=2012))<<2) | (unsigned((q34<=632))<<3) | (unsigned((q19<=1))<<4)];
    return finish(raw,d);
  }
  case 11: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q19=uint16_t(q16?1+2*(q17==(c)+1)+(q16&1):0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f11_0[(unsigned((q35<=2306))<<0) | (unsigned((q20<=360))<<1) | (unsigned((q19<=2))<<2) | (unsigned((raw<=9))<<3) | (unsigned((q16<=353))<<4)];
    d+=f11_1[(unsigned((q35<=2194))<<0) | (unsigned((q24<=632))<<1) | (unsigned((q35<=2047))<<2) | (unsigned((q16<=353))<<3) | (unsigned((raw<=48))<<4)];
    d+=f11_2[(unsigned((q35<=2284))<<0) | (unsigned((q20<=482))<<1) | (unsigned((q39<=16))<<2) | (unsigned((q16<=353))<<3) | (unsigned((q35<=2047))<<4)];
    d+=f11_3[(unsigned((q35<=2306))<<0) | (unsigned((raw<=4))<<1) | (unsigned((q24<=632))<<2) | (unsigned((q20<=482))<<3) | (unsigned((q34<=507))<<4)];
    d+=f11_4[(unsigned((q35<=2284))<<0) | (unsigned((raw<=496))<<1) | (unsigned((q20<=360))<<2) | (unsigned((q35<=2050))<<3) | (unsigned((q39<=16))<<4)];
    return finish(raw,d);
  }
  case 13: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f13_0[(unsigned((q35<=1910))<<0) | (unsigned((q34<=694))<<1) | (unsigned((q16<=516))<<2) | (unsigned((q34<=513))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_1[(unsigned((q35<=1910))<<0) | (unsigned((q34<=694))<<1) | (unsigned((q16<=516))<<2) | (unsigned((q34<=591))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_2[(unsigned((q35<=1910))<<0) | (unsigned((q34<=513))<<1) | (unsigned((q16<=516))<<2) | (unsigned((c<=590))<<3) | (unsigned((q34<=591))<<4)];
    d+=f13_3[(unsigned((q34<=694))<<0) | (unsigned((q35<=1910))<<1) | (unsigned((q16<=516))<<2) | (unsigned((c<=556))<<3) | (unsigned((c<=590))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((q34<=694))<<0) | (unsigned((q16<=516))<<1) | (unsigned((c<=590))<<2) | (unsigned((q35<=1910))<<3) | (unsigned((q34<=591))<<4)];
    d+=f13_5[(unsigned((q34<=694))<<0) | (unsigned((q16<=516))<<1) | (unsigned((c<=590))<<2) | (unsigned((q34<=513))<<3) | (unsigned((q35<=1910))<<4)];
    return finish(raw,d);
  }
  case 14: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q32=uint16_t(p.last);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f14_0[(unsigned((q35<=2047))<<0) | (unsigned((q33<=2))<<1) | (unsigned((q33<=7))<<2) | (unsigned((c<=1220))<<3) | (unsigned((q33<=6))<<4)];
    d+=f14_1[(unsigned((q35<=2047))<<0) | (unsigned((q33<=2))<<1) | (unsigned((q35<=1589))<<2) | (unsigned((q28<=1502))<<3) | (unsigned((q33<=6))<<4)];
    d+=f14_2[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((q28<=1525))<<2) | (unsigned((c<=1221))<<3) | (unsigned((q16<=1560))<<4)];
    d+=f14_3[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((q33<=3))<<2) | (unsigned((q16<=2333))<<3) | (unsigned((q32<=243))<<4)];
    d+=f14_4[(unsigned((q35<=2047))<<0) | (unsigned((c<=1220))<<1) | (unsigned((q32<=243))<<2) | (unsigned((q28<=1508))<<3) | (unsigned((q16<=1529))<<4)];
    d+=f14_5[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((q28<=1525))<<2) | (unsigned((q28<=1502))<<3) | (unsigned((c<=1220))<<4)];
    d+=f14_6[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((q16<=2333))<<2) | (unsigned((raw<=301))<<3) | (unsigned((q33<=7))<<4)];
    d+=f14_7[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((raw<=143))<<2) | (unsigned((q33<=3))<<3) | (unsigned((q32<=420))<<4)];
    d+=f14_8[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((c<=1220))<<2) | (unsigned((q33<=6))<<3) | (unsigned((q16<=2333))<<4)];
    d+=f14_9[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1) | (unsigned((raw<=301))<<2) | (unsigned((q28<=1525))<<3) | (unsigned((q16<=1560))<<4)];
    d+=f14_10[(unsigned((q35<=2047))<<0) | (unsigned((q20<=1594))<<1)];
    d+=f14_11[(unsigned((q35<=2047))<<0)];
    return finish(raw,d);
  }
  case 15: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f15_0[(unsigned((q20<=65))<<0) | (unsigned((raw<=5))<<1) | (unsigned((q16<=763))<<2) | (unsigned((q24<=658))<<3) | (unsigned((c<=1238))<<4)];
    d+=f15_1[(unsigned((q35<=2106))<<0) | (unsigned((raw<=21))<<1) | (unsigned((q24<=154))<<2) | (unsigned((q20<=173))<<3) | (unsigned((c<=1238))<<4)];
    d+=f15_2[(unsigned((q20<=65))<<0) | (unsigned((c<=1251))<<1) | (unsigned((raw<=423))<<2) | (unsigned((q35<=1808))<<3) | (unsigned((q24<=154))<<4)];
    d+=f15_3[(unsigned((q35<=2106))<<0) | (unsigned((raw<=1))<<1) | (unsigned((raw<=53))<<2) | (unsigned((q16<=763))<<3) | (unsigned((q24<=658))<<4)];
    d+=f15_4[(unsigned((q16<=67))<<0) | (unsigned((c<=1243))<<1) | (unsigned((raw<=109))<<2) | (unsigned((q24<=658))<<3) | (unsigned((c<=1238))<<4)];
    d+=f15_5[(unsigned((q16<=2502))<<0) | (unsigned((raw<=2))<<1) | (unsigned((q20<=173))<<2) | (unsigned((raw<=423))<<3) | (unsigned((c<=1238))<<4)];
    d+=f15_6[(unsigned((q20<=65))<<0) | (unsigned((raw<=53))<<1) | (unsigned((raw<=109))<<2) | (unsigned((q35<=2106))<<3) | (unsigned((q24<=658))<<4)];
    return finish(raw,d);
  }
  case 16: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q19=uint16_t(q16?1+2*(q17==(c)+1)+(q16&1):0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q29=uint16_t(q28>>1);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    int d=0;
    d+=f16_0[(unsigned((q28<=919))<<0) | (unsigned((q19<=1))<<1) | (unsigned((q35<=2048))<<2) | (unsigned((q29<=694))<<3) | (unsigned((raw<=156))<<4)];
    d+=f16_1[(unsigned((q33<=3))<<0) | (unsigned((q24<=919))<<1) | (unsigned((q16<=2609))<<2) | (unsigned((raw<=156))<<3) | (unsigned((q19<=1))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f16_2[(unsigned((q33<=3))<<0) | (unsigned((q28<=919))<<1) | (unsigned((q35<=2048))<<2) | (unsigned((q16<=2609))<<3) | (unsigned((raw<=156))<<4)];
    d+=f16_3[(unsigned((q33<=3))<<0) | (unsigned((q28<=919))<<1) | (unsigned((q29<=694))<<2) | (unsigned((q16<=2609))<<3) | (unsigned((q19<=1))<<4)];
    return finish(raw,d);
  }
  case 17: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q22=uint16_t(q20?1+families[q21-1]:0);
    const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q25=uint16_t(q24>>1);
    const uint16_t q27=uint16_t(q24?1+2*(q25==(c)+1)+(q24&1):0);
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q29=uint16_t(q28>>1);
    const uint16_t q31=uint16_t(q28?1+2*(q29==(c)+1)+(q28&1):0);
    const uint16_t q32=uint16_t(p.last);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f17_0[(unsigned((q32<=53))<<0) | (unsigned((q27<=2))<<1) | (unsigned((q31<=1))<<2) | (unsigned((q35<=2047))<<3) | (unsigned((q33<=0))<<4)];
    d+=f17_1[(unsigned((q28<=2649))<<0) | (unsigned((raw<=34))<<1) | (unsigned((c<=1308))<<2) | (unsigned((q33<=0))<<3) | (unsigned((q20<=2623))<<4)];
    d+=f17_2[(unsigned((q34<=710))<<0) | (unsigned((c<=1310))<<1) | (unsigned((q27<=2))<<2) | (unsigned((c<=1308))<<3) | (unsigned((q22<=17))<<4)];
    d+=f17_3[(unsigned((q39<=18))<<0) | (unsigned((q28<=2623))<<1) | (unsigned((raw<=87))<<2) | (unsigned((q16<=2623))<<3) | (unsigned((q23<=2))<<4)];
    d+=f17_4[(unsigned((q32<=471))<<0) | (unsigned((raw<=12))<<1) | (unsigned((q24<=2623))<<2) | (unsigned((raw<=39))<<3) | (unsigned((q27<=2))<<4)];
    d+=f17_5[(unsigned((q28<=2651))<<0) | (unsigned((q35<=2047))<<1) | (unsigned((q16<=2623))<<2) | (unsigned((q28<=2641))<<3) | (unsigned((q28<=2646))<<4)];
    d+=f17_6[(unsigned((q35<=2055))<<0) | (unsigned((q20<=2644))<<1) | (unsigned((q16<=2644))<<2) | (unsigned((q39<=18))<<3) | (unsigned((raw<=141))<<4)];
    d+=f17_7[(unsigned((q28<=2649))<<0) | (unsigned((c<=1318))<<1) | (unsigned((raw<=87))<<2) | (unsigned((q31<=1))<<3) | (unsigned((q28<=2646))<<4)];
    d+=f17_8[(unsigned((q28<=2641))<<0) | (unsigned((q29<=1319))<<1) | (unsigned((c<=1318))<<2) | (unsigned((raw<=87))<<3) | (unsigned((q32<=53))<<4)];
    d+=f17_9[(unsigned((q32<=471))<<0) | (unsigned((q28<=2649))<<1) | (unsigned((c<=1308))<<2) | (unsigned((q16<=2623))<<3) | (unsigned((raw<=195))<<4)];
    d+=f17_10[(unsigned((q23<=2))<<0) | (unsigned((raw<=195))<<1) | (unsigned((q27<=2))<<2) | (unsigned((q28<=2623))<<3) | (unsigned((q39<=18))<<4)];
    d+=f17_11[(unsigned((q22<=17))<<0) | (unsigned((q32<=53))<<1) | (unsigned((q35<=2055))<<2) | (unsigned((q24<=2623))<<3) | (unsigned((c<=1309))<<4)];
    return finish(raw,d);
  }
  case 18: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q18=uint16_t(q16?1+families[q17-1]:0);
    const uint16_t q19=uint16_t(q16?1+2*(q17==(c)+1)+(q16&1):0);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q29=uint16_t(q28>>1);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q34=uint16_t(clip(int(p.last)-r+512));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f18_0[(unsigned((q19<=1))<<0) | (unsigned((q16<=2722))<<1) | (unsigned((c<=1217))<<2) | (unsigned((q16<=2546))<<3) | (unsigned((q35<=1989))<<4)];
    d+=f18_1[(unsigned((q34<=512))<<0) | (unsigned((q33<=12))<<1) | (unsigned((q28<=2710))<<2) | (unsigned((raw<=495))<<3) | (unsigned((q17<=1306))<<4)];
    d+=f18_2[(unsigned((q20<=2723))<<0) | (unsigned((q28<=2716))<<1) | (unsigned((q19<=2))<<2) | (unsigned((q39<=6))<<3) | (unsigned((q33<=6))<<4)];
    d+=f18_3[(unsigned((q20<=2544))<<0) | (unsigned((q20<=2546))<<1) | (unsigned((c<=1217))<<2) | (unsigned((c<=1352))<<3) | (unsigned((q29<=1210))<<4)];
    d+=f18_4[(unsigned((q16<=2722))<<0) | (unsigned((q20<=2723))<<1) | (unsigned((q19<=2))<<2) | (unsigned((q39<=16))<<3) | (unsigned((q35<=1989))<<4)];
    d+=f18_5[(unsigned((q18<=13))<<0) | (unsigned((q16<=2425))<<1) | (unsigned((q19<=2))<<2) | (unsigned((q20<=0))<<3) | (unsigned((raw<=495))<<4)];
    d+=f18_6[(unsigned((q16<=2722))<<0) | (unsigned((q39<=12))<<1) | (unsigned((c<=1352))<<2) | (unsigned((q35<=2046))<<3) | (unsigned((q33<=6))<<4)];
    d+=f18_7[(unsigned((q20<=2544))<<0) | (unsigned((q16<=2545))<<1) | (unsigned((q39<=6))<<2) | (unsigned((q19<=1))<<3) | (unsigned((q35<=2046))<<4)];
    return finish(raw,d);
  }
  case 19: {
    const uint16_t q16=uint16_t(uint16_t(p.history>>0));
    const uint16_t q17=uint16_t(q16>>1);
    const uint16_t q20=uint16_t(uint16_t(p.history>>16));
    const uint16_t q21=uint16_t(q20>>1);
    const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
    const uint16_t q24=uint16_t(uint16_t(p.history>>32));
    const uint16_t q25=uint16_t(q24>>1);
    const uint16_t q27=uint16_t(q24?1+2*(q25==(c)+1)+(q24&1):0);
    const uint16_t q28=uint16_t(uint16_t(p.history>>48));
    const uint16_t q32=uint16_t(p.last);
    const uint16_t q33=uint16_t(8*(q16&1)+4*(q20&1)+2*(q24&1)+(q28&1));
    const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
    const uint16_t q39=uint16_t(uint16_t(bits(p.tick)));
    int d=0;
    d+=f19_0[(unsigned((q39<=8))<<0) | (unsigned((q33<=13))<<1) | (unsigned((q28<=302))<<2) | (unsigned((q27<=1))<<3) | (unsigned((raw<=217))<<4)];
    d+=f19_1[(unsigned((q28<=2695))<<0) | (unsigned((q39<=8))<<1) | (unsigned((q23<=1))<<2) | (unsigned((q24<=241))<<3) | (unsigned((q28<=302))<<4)];
    d+=f19_2[(unsigned((q33<=13))<<0) | (unsigned((c<=1291))<<1) | (unsigned((raw<=60))<<2) | (unsigned((c<=1343))<<3) | (unsigned((q20<=2408))<<4)];
    d+=f19_3[(unsigned((q39<=8))<<0) | (unsigned((c<=1261))<<1) | (unsigned((c<=1262))<<2) | (unsigned((raw<=358))<<3) | (unsigned((q35<=1991))<<4)];
    d+=f19_4[(unsigned((q28<=2695))<<0) | (unsigned((raw<=217))<<1) | (unsigned((q33<=3))<<2) | (unsigned((q20<=2408))<<3) | (unsigned((q32<=261))<<4)];
    d+=f19_5[(unsigned((q28<=163))<<0) | (unsigned((q33<=5))<<1) | (unsigned((q24<=241))<<2) | (unsigned((q27<=1))<<3) | (unsigned((q28<=302))<<4)];
    d+=f19_6[(unsigned((q35<=749))<<0) | (unsigned((q32<=194))<<1) | (unsigned((q28<=302))<<2) | (unsigned((q33<=5))<<3) | (unsigned((raw<=58))<<4)];
    d+=f19_7[(unsigned((q16<=73))<<0) | (unsigned((q32<=261))<<1) | (unsigned((c<=1291))<<2) | (unsigned((raw<=217))<<3) | (unsigned((raw<=358))<<4)];
    d+=f19_8[(unsigned((q28<=2672))<<0) | (unsigned((raw<=164))<<1) | (unsigned((q27<=1))<<2) | (unsigned((c<=1343))<<3) | (unsigned((q24<=241))<<4)];
    d+=f19_9[(unsigned((q39<=8))<<0) | (unsigned((q33<=13))<<1) | (unsigned((q27<=1))<<2) | (unsigned((q16<=73))<<3) | (unsigned((q33<=5))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 2 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=2;
const unsigned identity=0xCF02u;
const char revision[]="E10-M1-ST1 id=02 module=S scope=-1 run=S";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={3,4,17,0,46,36,34,19,-6,-31,-14,-24,22,2,-1,-21,25,62,26,23,39,23,76,34,18,-5,4,-13,41,12,7,-8};
constexpr int8_t f0_1[]={-15,-13,21,-8,11,0,35,15,2,-21,3,-26,7,-5,18,1,-20,-34,9,-14,0,-8,20,3,-15,-22,-19,-31,-3,-11,10,-5};
constexpr int8_t f0_2[]={8,1,-74,21,30,38,-16,16,6,15,-4,7,27,42,3,28,5,1,-36,5,18,-7,-26,-18,8,38,-3,0,37,33,-3,17};
constexpr int8_t f0_3[]={3,-6,0,0,-7,-19,0,0,13,1,13,25,4,-2,20,6,2,-14,0,0,-12,-13,0,0,8,3,5,18,-2,-7,5,0};
constexpr int8_t f0_4[]={-2,14,-3,2,0,0,3,24,37,20,-6,-2,0,0,-2,9,-9,17,-12,6,0,0,0,-11,3,46,-7,6,0,0,0,96};
constexpr int8_t f0_5[]={-18,11,-14,-16,1,1,-3,-3,15,4,-17,-21,16,0,2,2,-8,-24,-4,8,0,-2,-2,-1,-10,-17,-15,-11,4,0,1,-2};
constexpr int8_t f0_6[]={-4,-8,1,35,4,19,9,27,-2,-15,2,8,-2,16,0,3,-1,7,1,8,0,1,3,6,-2,-19,0,-7,-4,0,1,6};
constexpr int8_t f0_7[]={8,2,0,4,-11,1,14,0,-5,-1,0,13,18,-1,28,0,4,-1,0,13,39,-2,0,-2,3,-1,0,1,-49,0,0,0};
constexpr int8_t f0_8[]={-2,-10,14,-8,-44,-8,0,-1,3,13,-29,-12,-4,3,2,-1,0,-5,0,-2,-17,-3,6,1,-13,7,0,-5,-10,-10,3,0};
constexpr int8_t f0_9[]={-2,6,-1,2,6,21,2,2,4,-8,-3,-1,-3,8,-13,38,-1,5,4,-2,-13,-4,-30,6,-6,-1,1,0,-19,19,-3,1};
constexpr int8_t f1_0[]={-26,-10,38,-1,0,1,0,-56,18,-21,20,10,0,-1,0,-15,-10,-3,44,9,0,1,0,-35,1,10,70,19,0,13,0,-1};
constexpr int8_t f1_1[]={-24,-7,34,4,40,5,-9,-2,0,0,-14,-12,0,0,49,26,0,-1,0,4,0,-10,0,-14,0,0,0,-5,0,0,0,16};
constexpr int8_t f1_2[]={-4,-17,-3,21,7,-2,-2,3,0,0,-10,-6,0,0,-4,-10,0,0,4,23,0,0,-16,-5,0,0,6,-4,0,0,10,1};
constexpr int8_t f1_3[]={-13,1,-1,8,-15,-2,3,3,0,0,0,0,0,0,0,0,0,-6,-6,-3,31,-4,20,3,4,-30,2,-1,7,-16,27,14};
constexpr int8_t f1_4[]={0,-3,0,0,-4,7,6,-6,8,1,0,0,-11,0,14,-4,0,-5,0,0,-3,3,7,4,8,1,0,0,0,0,-1,3};
constexpr int8_t f1_5[]={-25,-4,20,1,-2,0,13,13,0,0,0,-18,0,2,0,-8,0,0,0,0,12,-20,19,1,0,0,0,0,0,-4,0,2};
constexpr int8_t f1_6[]={0,-2,0,0,-6,-6,0,0,1,-4,0,0,4,-9,0,0,-5,2,1,3,5,-1,23,17,-7,18,-7,11,-4,-10,7,13};
constexpr int8_t f1_7[]={-22,-18,-9,0,2,0,0,-3,0,-5,0,2,0,-4,0,1,12,-19,2,0,-15,26,21,4,0,-55,0,-1,0,-17,0,-1};
constexpr int8_t f1_8[]={-36,-7,38,-30,4,0,9,-1,0,5,0,-3,2,1,0,0,2,-4,10,-23,-5,3,48,-4,0,-6,0,0,15,-2,3,6};
constexpr int8_t f1_9[]={-3,0,-12,1,-7,0,6,13,0,0,0,0,16,2,0,-1,0,0,-5,3,-1,0,11,4,0,0,0,0,-21,-5,0,-1};
constexpr int8_t f2_0[]={0,0,0,0,0,0,0,0,-11,6,-38,-16,6,24,-15,-3,-32,-14,-45,-25,-35,0,-25,-17,-19,-1,-27,-13,7,39,-12,8};
constexpr int8_t f2_1[]={-21,-33,-21,-15,-9,-13,-5,-8,-6,-21,-12,-10,-2,-14,19,-9,-7,-13,3,-6,1,-6,16,2,-8,-18,3,-1,6,-8,62,11};
constexpr int8_t f2_2[]={0,-12,1,2,-25,-17,4,-26,-1,-4,1,-3,10,-1,7,-1,0,3,0,-12,1,0,35,26,-5,-8,1,-3,-1,-3,9,2};
constexpr int8_t f2_3[]={-12,4,0,-1,5,-9,3,-1,-9,-26,-14,-7,-33,-4,-9,-1,-27,7,0,-3,-9,-2,4,0,11,-12,5,3,-1,-6,4,1};
constexpr int8_t f2_4[]={-14,0,-3,3,0,0,0,0,0,-1,4,-3,0,0,0,0,-5,0,-7,1,-6,0,8,5,-9,-1,-3,0,-1,-4,-3,3};
constexpr int8_t f2_5[]={1,-1,0,0,25,-40,0,0,-2,3,-31,12,4,1,-3,0,1,-4,0,0,2,26,0,0,-2,5,-2,14,5,-1,-2,1};
constexpr int8_t f3_0[]={18,-49,31,-10,29,-18,32,16,12,-39,-5,0,-3,-18,5,1,16,-8,12,-4,26,-2,4,9,2,-11,-13,-13,26,-10,-12,-1};
constexpr int8_t f3_1[]={4,-12,6,-13,15,-4,7,2,9,-3,11,-1,16,-1,-1,7,1,-10,-20,-11,23,-2,-9,-3,3,0,1,-2,9,-7,1,3};
constexpr int8_t f3_2[]={16,12,44,-1,12,-3,9,-3,-8,16,6,-2,0,-6,5,0,0,0,4,-9,0,0,2,11,0,0,11,0,0,0,-1,2};
constexpr int8_t f3_3[]={18,-2,5,11,0,-25,3,-2,11,16,1,-4,-2,-7,-3,2,0,0,0,0,11,-28,1,-2,0,0,0,0,-6,-12,2,0};
constexpr int8_t f3_4[]={-24,10,0,0,-35,3,16,-7,-6,1,0,0,-1,7,1,0,5,-1,0,0,4,1,1,6,-3,0,0,0,3,4,-1,-2};
constexpr int8_t f4_0[]={-6,-4,-11,-2,1,0,19,13,-4,-4,-11,4,6,0,7,15,-7,-3,-3,-9,3,4,43,-26,-6,2,-4,10,-5,2,29,13};
constexpr int8_t f4_1[]={-12,7,0,0,12,3,0,0,15,-10,0,0,-3,3,0,0,-7,14,39,31,20,-2,16,21,-10,-6,1,-9,-6,0,-11,9};
constexpr int8_t f4_2[]={2,-2,2,0,4,-31,-3,0,5,0,-5,-1,-19,-23,1,4,0,0,0,0,0,0,-5,43,0,0,0,0,0,0,16,-17};
constexpr int8_t f4_3[]={-3,9,0,-96,0,0,0,0,-1,3,0,0,-3,24,0,3,-10,-9,0,-13,0,0,0,0,0,3,0,0,13,15,0,-30};
constexpr int8_t f4_4[]={-1,-3,1,4,-1,-3,20,8,-3,0,-7,3,-1,0,9,2,-3,-5,10,14,-1,5,10,-14,1,0,1,2,-13,0,40,8};
constexpr int8_t f4_5[]={4,7,3,0,0,-8,19,0,-7,2,-2,0,13,-4,0,0,22,-13,1,-11,0,0,-11,-12,-17,-1,0,6,28,6,0,-5};
constexpr int8_t f5_0[]={0,3,0,0,-23,2,-16,18,0,1,0,0,0,5,0,13,-18,1,0,0,-22,-2,-15,15,0,3,0,0,0,13,0,30};
constexpr int8_t f5_1[]={-4,0,0,0,-15,2,1,8,3,3,0,0,-12,2,-3,19,0,0,0,0,0,0,-26,-17,0,0,0,0,0,0,24,96};
constexpr int8_t f5_2[]={2,2,-5,0,0,-1,0,3,0,0,0,0,0,0,0,0,-25,-6,-19,2,0,6,0,10,-3,1,-3,-2,0,-2,0,3};
constexpr int8_t f5_3[]={0,0,0,0,0,0,0,0,-5,1,0,0,0,0,0,0,-6,-1,0,0,12,0,-14,-1,9,-4,0,0,29,12,-6,1};
constexpr int8_t f5_4[]={0,2,0,0,0,0,0,0,-17,0,0,0,2,-1,0,0,-1,0,8,-8,0,0,0,0,-7,29,60,-3,-2,2,5,5};
constexpr int8_t f6_0[]={-8,3,0,0,-7,0,0,0,7,-1,0,0,3,3,0,0,4,0,-9,-3,1,-1,-16,12,16,5,-9,-6,12,-14,-8,37};
constexpr int8_t f6_1[]={0,7,0,1,0,-2,25,5,0,0,0,0,-17,-3,-5,-10,-8,4,-2,0,-3,-3,11,-8,0,0,0,0,-5,2,1,1};
constexpr int8_t f6_2[]={-2,0,9,2,0,0,0,0,0,0,14,13,0,0,0,0,0,0,12,-14,-5,-5,0,7,0,0,12,15,0,0,-40,-32};
constexpr int8_t f8_0[]={-3,-26,4,-51,-5,-1,-6,-39,13,-12,-5,-36,3,-5,22,-9,27,-23,-17,-52,31,4,8,-12,10,-14,5,3,51,30,28,5};
constexpr int8_t f8_1[]={1,-21,-2,-30,2,-16,3,-20,17,-15,14,-23,25,5,7,-7,0,0,-10,-16,13,10,2,-1,24,-5,0,-31,20,9,5,3};
constexpr int8_t f8_2[]={-3,-8,-14,-6,-19,1,-28,-16,-10,9,-11,0,-16,2,-20,-2,0,15,-8,-5,-2,16,-21,-7,-1,18,-2,8,1,11,10,5};
constexpr int8_t f8_3[]={-18,1};
constexpr int8_t f8_4[]={-11,-13,12,-13,-10,4,12,-11,-15,-6,-11,1,-15,0,-2,2,0,0,0,0,-11,12,-14,10,0,0,0,0,8,2,10,4};
constexpr int8_t f9_0[]={-2,5,-11,9,0,-4,-9,-4,8,17,-17,-17,1,22,-17,3,-2,-2,11,9,4,14,-1,14,13,51,6,15,-6,14,-12,2};
constexpr int8_t f9_1[]={-3,4,0,0,9,9,0,0,-1,-8,0,-3,-1,-1,0,58,-13,-1,0,0,-4,6,0,0,75,11,26,96,13,28,4,78};
constexpr int8_t f9_2[]={-29,2,-9,1,-10,70,46,71,-7,-2,-15,-4,-9,10,-18,0,-1,6,-15,-2,0,0,0,0,-13,4,-23,-2,0,0,0,0};
constexpr int8_t f9_3[]={-2,-3,0,0,1,0,0,0,13,3,-2,5,-20,-4,-1,5,-15,-1,0,0,19,5,0,0,11,26,24,32,-4,-8,1,3};
constexpr int8_t f9_4[]={0,8,-10,-1,0,8,-1,-1,0,1,-2,1,0,3,-14,0,10,-9,-9,1,2,-11,-25,-1,3,8,13,7,2,-91,12,0};
constexpr int8_t f9_5[]={-4,-15,0,0,32,7,0,0,0,0,-30,9,0,0,2,-3,7,-1,3,10,4,1,-16,-4,0,0,7,0,0,0,-4,2};
constexpr int8_t f9_6[]={-2,-1,-10,1,1,-3,-7,46,-1,0,-8,13,7,-1,0,22,2,-1,-2,3,0,0,-5,6,1,-3,-26,6,-1,1,96,-13};
constexpr int8_t f10_0[]={-18,3,0,0,-9,0,0,0,0,0,0,0,9,0,0,0,-8,-1,-3,-4,-12,0,-5,5,0,0,0,0,-7,-1,-9,-1};
constexpr int8_t f10_1[]={-7,1,0,0,0,0,0,0,-4,-3,-3,0,0,0,0,0,-4,0,0,0,5,0,0,0,-3,1,-5,0,-5,-4,-3,0};
constexpr int8_t f10_2[]={-2,-1,0,0,-1,0,0,0,0,0,0,0,0,0,0,0,0,0,-4,0,-5,0,-1,0,0,0,0,-2,0,0,-1,1};
constexpr int8_t f10_3[]={1,0,0,0,-2,0,-2,0,0,0,0,0,0,0,0,0,-1,0,0,0,-3,-1,0,0,2,-1,0,0,-2,1,-1,1};
constexpr int8_t f11_0[]={-1,15,2,-2,16,-4,20,3,0,0,0,0,0,0,0,0,-2,33,-3,19,16,-3,11,13,2,30,-13,18,51,0,-1,-3};
constexpr int8_t f11_1[]={-1,6,-26,5,0,0,0,0,-29,14,-4,-6,0,0,0,0,-1,13,1,6,16,-2,-7,13,1,14,-7,9,23,0,18,-1};
constexpr int8_t f11_2[]={2,1,-3,11,-2,-3,0,4,-5,0,16,4,17,-5,-6,33,0,0,0,8,0,0,-2,4,0,0,4,-3,0,0,-8,0};
constexpr int8_t f13_0[]={-10,-2,-6,-1,0,0,-9,-1};
constexpr int8_t f13_1[]={-4,0};
constexpr int8_t f13_2[]={-2,0};
constexpr int8_t f13_3[]={-1,0};
constexpr int8_t f13_4[]={1,-1,2,-3,0,0,3,-1};
constexpr int8_t f13_5[]={1,0};
constexpr int8_t f14_0[]={24,-10,0,-19,-13,10,14,-20,-4,-5,14,1,-3,6,17,-49,-30,3,-13,-56,-17,3,-18,-13,-6,0,1,-1,-4,1,-48,-27};
constexpr int8_t f14_1[]={-10,0,1,0,-36,0,19,0,0,0,0,0,13,0,1,0,-3,-23,-1,-4,-5,-18,2,-26,0,0,0,0,-4,9,0,-5};
constexpr int8_t f14_2[]={0,-13,0,1,0,3,2,-19,25,-31,-30,-8,-6,0,1,-19,0,0,1,-13,0,0,0,-7,0,0,-7,11,0,0,1,-5};
constexpr int8_t f14_3[]={18,-5,0,-2,-12,2,-1,0,-4,3,0,2,-5,0,0,0,0,-15,10,-1,-10,-13,1,1,14,-11,16,-26,-5,-1,-23,-3};
constexpr int8_t f15_0[]={5,18,0,0,-3,7,0,0,-2,9,0,0,-8,-2,0,0,23,63,44,21,4,19,34,67,0,44,19,36,-10,5,27,42};
constexpr int8_t f15_1[]={15,-19,0,0,0,4,14,26,0,0,0,0,0,29,0,52,4,9,0,0,-4,2,8,13,-41,-77,0,0,-7,-7,-21,25};
constexpr int8_t f15_2[]={6,-12,0,0,24,3,18,9,0,0,-6,9,0,0,2,-1,6,-76,0,0,52,-12,6,-8,0,0,-4,4,0,0,2,-2};
constexpr int8_t f15_3[]={1,9,0,0,0,0,0,0,-5,-10,0,0,1,5,29,38,-4,2,0,0,0,0,0,0,10,1,0,0,-1,1,3,49};
constexpr int8_t f15_4[]={29,-9,1,0,0,0,-14,-3,0,0,0,-7,0,0,5,6,3,14,-11,-4,0,0,-14,13,0,0,17,19,0,0,31,3};
constexpr int8_t f16_0[]={0,3,0,15};
constexpr int8_t f16_1[]={0,1,0,6};
constexpr int8_t f17_0[]={0,0,11,0,-27,0,-12,0,0,0,-28,0,0,0,34,0,-4,-1,5,16,-13,2,9,23,0,0,11,96,0,0,17,31};
constexpr int8_t f17_1[]={-1,1,0,0,-5,-11,0,0,1,-1,0,0,-2,-2,0,0,-2,-3,3,33,-18,-2,10,1,-2,1,5,11,-6,5,3,13};
constexpr int8_t f17_2[]={1,-1,10,-10,4,0,5,20,0,0,0,0,0,0,0,0,-5,-6,-3,-6,6,10,1,-1,2,-1,-1,0,-2,-7,-5,6};
constexpr int8_t f17_3[]={20,3,0,0,-3,-4,0,0,-18,3,-21,-32,-3,0,1,1,-1,1,0,0,0,0,0,0,-7,8,16,-19,-4,0,7,7};
constexpr int8_t f19_0[]={5,-8,0,0,3,-3,0,0,7,-37,0,0,16,-1,0,0,2,-25,1,-3,13,-5,0,-2,12,-31,-2,-10,47,2,-2,8};
constexpr int8_t f19_1[]={-6,3,-38,-14,-21,-3,-35,-6,0,4,-9,-1,-12,0,-14,2,0,0,0,0,6,6,-4,4,0,0,0,0,14,-1,-7,-2};
constexpr int8_t f19_2[]={-5,0,-20,-3,-73,31,-23,-27,0,0,0,0,-48,4,2,2,19,-6,-2,1,-40,43,-52,17,0,0,0,0,-33,0,3,-1};
constexpr int8_t f19_3[]={24,-1,-15,-1,-4,1,4,-3,0,0,0,0,-23,-6,5,4,11,0,-1,0,-22,-5,-4,8,0,0,0,0,-14,2,1,-1};
constexpr int8_t f19_4[]={-2,4,-3,0,7,-4,-2,-5,0,0,1,-6,0,0,16,10,-3,-1,0,3,4,-3,-1,0,0,0,2,-6,0,0,-1,-1};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.lw0||a.aw0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q61=uint16_t(evidence.cover[1]);
    const uint16_t q62=uint16_t(evidence.thin[0]);
    const uint16_t q63=uint16_t(evidence.thin[1]);
    const uint16_t q66=uint16_t(evidence.narrow[0]);
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
    int d=0;
    d+=f0_0[(unsigned((q67<=1))<<0) | (unsigned((q66<=5))<<1) | (unsigned((q62<=3))<<2) | (unsigned((q79<=3))<<3) | (unsigned((raw<=224))<<4)];
    d+=f0_1[(unsigned((q79<=2))<<0) | (unsigned((q63<=4))<<1) | (unsigned((raw<=350))<<2) | (unsigned((q66<=1))<<3) | (unsigned((q67<=1))<<4)];
    d+=f0_2[(unsigned((q61<=2))<<0) | (unsigned((q79<=4))<<1) | (unsigned((q62<=3))<<2) | (unsigned((raw<=462))<<3) | (unsigned((q66<=2))<<4)];
    d+=f0_3[(unsigned((q67<=1))<<0) | (unsigned((raw<=205))<<1) | (unsigned((q79<=2))<<2) | (unsigned((raw<=391))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_4[(unsigned((q63<=4))<<0) | (unsigned((q79<=4))<<1) | (unsigned((raw<=97))<<2) | (unsigned((c<=1))<<3) | (unsigned((q61<=2))<<4)];
    d+=f0_5[(unsigned((q66<=1))<<0) | (unsigned((q67<=5))<<1) | (unsigned((raw<=439))<<2) | (unsigned((q62<=3))<<3) | (unsigned((q79<=2))<<4)];
    d+=f0_6[(unsigned((q61<=2))<<0) | (unsigned((raw<=268))<<1) | (unsigned((q62<=3))<<2) | (unsigned((c<=5))<<3) | (unsigned((q66<=2))<<4)];
    d+=f0_7[(unsigned((q79<=4))<<0) | (unsigned((raw<=149))<<1) | (unsigned((c<=1))<<2) | (unsigned((q67<=5))<<3) | (unsigned((q66<=2))<<4)];
    d+=f0_8[(unsigned((q79<=2))<<0) | (unsigned((c<=7))<<1) | (unsigned((raw<=391))<<2) | (unsigned((q67<=5))<<3) | (unsigned((q62<=3))<<4)];
    d+=f0_9[(unsigned((q63<=4))<<0) | (unsigned((q62<=3))<<1) | (unsigned((q61<=2))<<2) | (unsigned((c<=1))<<3) | (unsigned((q67<=1))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q50=uint16_t(this->a.aw0);
    const uint16_t q51=uint16_t(this->a.ah0);
    const uint16_t q54=uint16_t(evidence.pieces[0]);
    const uint16_t q55=uint16_t(evidence.pieces[1]);
    const uint16_t q61=uint16_t(evidence.cover[1]);
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
    int d=0;
    d+=f1_0[(unsigned((q79<=5))<<0) | (unsigned((c<=15))<<1) | (unsigned((q79<=3))<<2) | (unsigned((raw<=220))<<3) | (unsigned((q61<=7))<<4)];
    d+=f1_1[(unsigned((q79<=6))<<0) | (unsigned((q67<=8))<<1) | (unsigned((c<=15))<<2) | (unsigned((q50<=0))<<3) | (unsigned((q79<=2))<<4)];
    d+=f1_2[(unsigned((q54<=1))<<0) | (unsigned((c<=22))<<1) | (unsigned((q79<=3))<<2) | (unsigned((raw<=103))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_3[(unsigned((q79<=6))<<0) | (unsigned((raw<=332))<<1) | (unsigned((q61<=7))<<2) | (unsigned((c<=12))<<3) | (unsigned((c<=20))<<4)];
    d+=f1_4[(unsigned((q67<=8))<<0) | (unsigned((c<=13))<<1) | (unsigned((c<=22))<<2) | (unsigned((q55<=1))<<3) | (unsigned((q51<=4))<<4)];
    d+=f1_5[(unsigned((q78<=9))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=332))<<2) | (unsigned((q79<=4))<<3) | (unsigned((raw<=131))<<4)];
    d+=f1_6[(unsigned((q51<=3))<<0) | (unsigned((c<=12))<<1) | (unsigned((raw<=131))<<2) | (unsigned((q67<=5))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_7[(unsigned((q79<=5))<<0) | (unsigned((raw<=432))<<1) | (unsigned((q54<=1))<<2) | (unsigned((q79<=2))<<3) | (unsigned((c<=20))<<4)];
    d+=f1_8[(unsigned((q78<=9))<<0) | (unsigned((q51<=3))<<1) | (unsigned((raw<=412))<<2) | (unsigned((q54<=1))<<3) | (unsigned((c<=13))<<4)];
    d+=f1_9[(unsigned((q61<=7))<<0) | (unsigned((raw<=204))<<1) | (unsigned((c<=17))<<2) | (unsigned((c<=14))<<3) | (unsigned((q79<=2))<<4)];
    return finish(raw,d);
  }
  case 2: {
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q70=uint16_t(clip(lw+lh));
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q95=uint16_t(evidence.above);
    int d=0;
    d+=f2_0[(unsigned((q78<=2))<<0) | (unsigned((q70<=11))<<1) | (unsigned((q67<=1))<<2) | (unsigned((q95<=3))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_1[(unsigned((q70<=11))<<0) | (unsigned((q67<=1))<<1) | (unsigned((q78<=2))<<2) | (unsigned((raw<=71))<<3) | (unsigned((q95<=3))<<4)];
    d+=f2_2[(unsigned((q70<=11))<<0) | (unsigned((q67<=1))<<1) | (unsigned((q78<=2))<<2) | (unsigned((raw<=453))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_3[(unsigned((q70<=11))<<0) | (unsigned((q95<=3))<<1) | (unsigned((q67<=1))<<2) | (unsigned((raw<=195))<<3) | (unsigned((q78<=2))<<4)];
    d+=f2_4[(unsigned((q95<=3))<<0) | (unsigned((q67<=1))<<1) | (unsigned((raw<=72))<<2) | (unsigned((q70<=11))<<3) | (unsigned((raw<=401))<<4)];
    d+=f2_5[(unsigned((q78<=2))<<0) | (unsigned((raw<=298))<<1) | (unsigned((c<=26))<<2) | (unsigned((raw<=401))<<3) | (unsigned((q67<=1))<<4)];
    return finish(raw,d);
  }
  case 3: {
    const uint16_t q61=uint16_t(evidence.cover[1]);
    const uint16_t q71=uint16_t(clip(aw+ah));
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q95=uint16_t(evidence.above);
    int d=0;
    d+=f3_0[(unsigned((q71<=11))<<0) | (unsigned((c<=28))<<1) | (unsigned((raw<=413))<<2) | (unsigned((q61<=7))<<3) | (unsigned((q95<=3))<<4)];
    d+=f3_1[(unsigned((q71<=11))<<0) | (unsigned((c<=28))<<1) | (unsigned((raw<=387))<<2) | (unsigned((q78<=3))<<3) | (unsigned((q61<=7))<<4)];
    d+=f3_2[(unsigned((q71<=11))<<0) | (unsigned((raw<=443))<<1) | (unsigned((c<=29))<<2) | (unsigned((q95<=3))<<3) | (unsigned((raw<=376))<<4)];
    d+=f3_3[(unsigned((q61<=7))<<0) | (unsigned((raw<=462))<<1) | (unsigned((c<=29))<<2) | (unsigned((q71<=11))<<3) | (unsigned((c<=28))<<4)];
    d+=f3_4[(unsigned((q78<=3))<<0) | (unsigned((raw<=354))<<1) | (unsigned((raw<=376))<<2) | (unsigned((q95<=3))<<3) | (unsigned((c<=29))<<4)];
    return finish(raw,d);
  }
  case 4: {
    const uint16_t q55=uint16_t(evidence.pieces[1]);
    const uint16_t q61=uint16_t(evidence.cover[1]);
    const uint16_t q63=uint16_t(evidence.thin[1]);
    const uint16_t q70=uint16_t(clip(lw+lh));
    const uint16_t q71=uint16_t(clip(aw+ah));
    int d=0;
    d+=f4_0[(unsigned((q71<=11))<<0) | (unsigned((raw<=283))<<1) | (unsigned((q61<=7))<<2) | (unsigned((q70<=13))<<3) | (unsigned((q63<=4))<<4)];
    d+=f4_1[(unsigned((q71<=12))<<0) | (unsigned((raw<=206))<<1) | (unsigned((q70<=13))<<2) | (unsigned((q55<=2))<<3) | (unsigned((c<=34))<<4)];
    d+=f4_2[(unsigned((q63<=7))<<0) | (unsigned((c<=34))<<1) | (unsigned((raw<=307))<<2) | (unsigned((q71<=11))<<3) | (unsigned((raw<=91))<<4)];
    d+=f4_3[(unsigned((q61<=7))<<0) | (unsigned((q61<=4))<<1) | (unsigned((raw<=111))<<2) | (unsigned((raw<=439))<<3) | (unsigned((q63<=7))<<4)];
    d+=f4_4[(unsigned((q71<=12))<<0) | (unsigned((raw<=206))<<1) | (unsigned((q61<=7))<<2) | (unsigned((q70<=13))<<3) | (unsigned((q63<=4))<<4)];
    d+=f4_5[(unsigned((q61<=4))<<0) | (unsigned((q55<=2))<<1) | (unsigned((raw<=283))<<2) | (unsigned((c<=34))<<3) | (unsigned((q63<=4))<<4)];
    return finish(raw,d);
  }
  case 5: {
    const uint16_t q70=uint16_t(clip(lw+lh));
    int d=0;
    d+=f5_0[(unsigned((q70<=11))<<0) | (unsigned((raw<=39))<<1) | (unsigned((raw<=149))<<2) | (unsigned((q70<=8))<<3) | (unsigned((c<=57))<<4)];
    d+=f5_1[(unsigned((q70<=11))<<0) | (unsigned((raw<=19))<<1) | (unsigned((raw<=149))<<2) | (unsigned((c<=47))<<3) | (unsigned((raw<=3))<<4)];
    d+=f5_2[(unsigned((q70<=11))<<0) | (unsigned((raw<=177))<<1) | (unsigned((q70<=8))<<2) | (unsigned((c<=55))<<3) | (unsigned((c<=57))<<4)];
    d+=f5_3[(unsigned((q70<=11))<<0) | (unsigned((c<=43))<<1) | (unsigned((c<=47))<<2) | (unsigned((raw<=177))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_4[(unsigned((q70<=8))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=58))<<2) | (unsigned((c<=59))<<3) | (unsigned((raw<=177))<<4)];
    return finish(raw,d);
  }
  case 6: {
    const uint16_t q70=uint16_t(clip(lw+lh));
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q94=uint16_t(evidence.left);
    int d=0;
    d+=f6_0[(unsigned((q78<=2))<<0) | (unsigned((c<=71))<<1) | (unsigned((q70<=7))<<2) | (unsigned((raw<=65))<<3) | (unsigned((c<=89))<<4)];
    d+=f6_1[(unsigned((q78<=2))<<0) | (unsigned((raw<=254))<<1) | (unsigned((c<=89))<<2) | (unsigned((c<=86))<<3) | (unsigned((q94<=2))<<4)];
    d+=f6_2[(unsigned((q78<=2))<<0) | (unsigned((raw<=33))<<1) | (unsigned((c<=70))<<2) | (unsigned((raw<=10))<<3) | (unsigned((c<=89))<<4)];
    return finish(raw,d);
  }
  case 8: {
    const uint16_t q48=uint16_t(this->a.lw0);
    const uint16_t q63=uint16_t(evidence.thin[1]);
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q70=uint16_t(clip(lw+lh));
    const uint16_t q71=uint16_t(clip(aw+ah));
    const uint16_t q93=uint16_t(evidence.support[1]);
    int d=0;
    d+=f8_0[(unsigned((q93<=1))<<0) | (unsigned((q67<=1))<<1) | (unsigned((q70<=13))<<2) | (unsigned((raw<=132))<<3) | (unsigned((q71<=13))<<4)];
    d+=f8_1[(unsigned((q93<=1))<<0) | (unsigned((q67<=1))<<1) | (unsigned((q48<=6))<<2) | (unsigned((raw<=337))<<3) | (unsigned((q63<=4))<<4)];
    d+=f8_2[(unsigned((q48<=7))<<0) | (unsigned((q93<=1))<<1) | (unsigned((q67<=1))<<2) | (unsigned((q71<=13))<<3) | (unsigned((raw<=132))<<4)];
    d+=f8_3[(unsigned((q48<=7))<<0)];
    d+=f8_4[(unsigned((q71<=13))<<0) | (unsigned((q63<=4))<<1) | (unsigned((raw<=337))<<2) | (unsigned((q48<=6))<<3) | (unsigned((raw<=132))<<4)];
    return finish(raw,d);
  }
  case 9: {
    const uint16_t q50=uint16_t(this->a.aw0);
    const uint16_t q51=uint16_t(this->a.ah0);
    const uint16_t q60=uint16_t(evidence.cover[0]);
    const uint16_t q92=uint16_t(evidence.support[0]);
    const uint16_t q94=uint16_t(evidence.left);
    const uint16_t q95=uint16_t(evidence.above);
    int d=0;
    d+=f9_0[(unsigned((q60<=7))<<0) | (unsigned((q92<=5))<<1) | (unsigned((q95<=3))<<2) | (unsigned((c<=172))<<3) | (unsigned((raw<=247))<<4)];
    d+=f9_1[(unsigned((q51<=5))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q60<=7))<<2) | (unsigned((raw<=3))<<3) | (unsigned((q94<=4))<<4)];
    d+=f9_2[(unsigned((q50<=6))<<0) | (unsigned((q92<=5))<<1) | (unsigned((raw<=13))<<2) | (unsigned((q95<=3))<<3) | (unsigned((c<=169))<<4)];
    d+=f9_3[(unsigned((q60<=7))<<0) | (unsigned((c<=171))<<1) | (unsigned((q94<=4))<<2) | (unsigned((c<=172))<<3) | (unsigned((raw<=96))<<4)];
    d+=f9_4[(unsigned((q50<=6))<<0) | (unsigned((raw<=491))<<1) | (unsigned((q92<=5))<<2) | (unsigned((q60<=7))<<3) | (unsigned((c<=169))<<4)];
    d+=f9_5[(unsigned((q51<=5))<<0) | (unsigned((c<=172))<<1) | (unsigned((q95<=3))<<2) | (unsigned((c<=171))<<3) | (unsigned((raw<=419))<<4)];
    d+=f9_6[(unsigned((q94<=4))<<0) | (unsigned((raw<=13))<<1) | (unsigned((c<=171))<<2) | (unsigned((q60<=7))<<3) | (unsigned((q51<=5))<<4)];
    return finish(raw,d);
  }
  case 10: {
    const uint16_t q51=uint16_t(this->a.ah0);
    int d=0;
    d+=f10_0[(unsigned((q51<=5))<<0) | (unsigned((raw<=178))<<1) | (unsigned((c<=761))<<2) | (unsigned((c<=716))<<3) | (unsigned((raw<=407))<<4)];
    d+=f10_1[(unsigned((q51<=5))<<0) | (unsigned((raw<=362))<<1) | (unsigned((c<=716))<<2) | (unsigned((raw<=407))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_2[(unsigned((q51<=5))<<0) | (unsigned((raw<=281))<<1) | (unsigned((c<=761))<<2) | (unsigned((raw<=178))<<3) | (unsigned((raw<=362))<<4)];
    d+=f10_3[(unsigned((q51<=5))<<0) | (unsigned((raw<=281))<<1) | (unsigned((raw<=329))<<2) | (unsigned((c<=716))<<3) | (unsigned((c<=761))<<4)];
    return finish(raw,d);
  }
  case 11: {
    const uint16_t q54=uint16_t(evidence.pieces[0]);
    const uint16_t q64=uint16_t(evidence.flags[0]);
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q70=uint16_t(clip(lw+lh));
    int d=0;
    d+=f11_0[(unsigned((q70<=7))<<0) | (unsigned((q67<=6))<<1) | (unsigned((raw<=9))<<2) | (unsigned((q54<=1))<<3) | (unsigned((q64<=0))<<4)];
    d+=f11_1[(unsigned((q70<=7))<<0) | (unsigned((q67<=6))<<1) | (unsigned((raw<=4))<<2) | (unsigned((q54<=1))<<3) | (unsigned((raw<=496))<<4)];
    d+=f11_2[(unsigned((q70<=7))<<0) | (unsigned((q64<=0))<<1) | (unsigned((q67<=6))<<2) | (unsigned((raw<=48))<<3) | (unsigned((q54<=1))<<4)];
    return finish(raw,d);
  }
  case 13: {
    const uint16_t q63=uint16_t(evidence.thin[1]);
    int d=0;
    d+=f13_0[(unsigned((q63<=2))<<0) | (unsigned((c<=590))<<1) | (unsigned((c<=556))<<2)];
    d+=f13_1[(unsigned((q63<=2))<<0)];
    d+=f13_2[(unsigned((q63<=2))<<0)];
    d+=f13_3[(unsigned((q63<=2))<<0)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((q63<=2))<<0) | (unsigned((c<=590))<<1) | (unsigned((c<=556))<<2)];
    d+=f13_5[(unsigned((q63<=2))<<0)];
    return finish(raw,d);
  }
  case 14: {
    const uint16_t q51=uint16_t(this->a.ah0);
    const uint16_t q63=uint16_t(evidence.thin[1]);
    const uint16_t q71=uint16_t(clip(aw+ah));
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q95=uint16_t(evidence.above);
    int d=0;
    d+=f14_0[(unsigned((q95<=2))<<0) | (unsigned((q78<=1))<<1) | (unsigned((c<=1221))<<2) | (unsigned((raw<=301))<<3) | (unsigned((q71<=10))<<4)];
    d+=f14_1[(unsigned((q51<=2))<<0) | (unsigned((q95<=2))<<1) | (unsigned((c<=1221))<<2) | (unsigned((c<=1220))<<3) | (unsigned((q63<=4))<<4)];
    d+=f14_2[(unsigned((q78<=1))<<0) | (unsigned((c<=1221))<<1) | (unsigned((raw<=301))<<2) | (unsigned((q51<=2))<<3) | (unsigned((c<=1220))<<4)];
    d+=f14_3[(unsigned((q95<=2))<<0) | (unsigned((raw<=301))<<1) | (unsigned((q71<=10))<<2) | (unsigned((c<=1221))<<3) | (unsigned((q78<=1))<<4)];
    return finish(raw,d);
  }
  case 15: {
    const uint16_t q58=uint16_t(evidence.offset[0]);
    const uint16_t q62=uint16_t(evidence.thin[0]);
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q93=uint16_t(evidence.support[1]);
    int d=0;
    d+=f15_0[(unsigned((q93<=1))<<0) | (unsigned((raw<=5))<<1) | (unsigned((q62<=7))<<2) | (unsigned((q58<=1))<<3) | (unsigned((raw<=53))<<4)];
    d+=f15_1[(unsigned((q93<=1))<<0) | (unsigned((raw<=8))<<1) | (unsigned((raw<=423))<<2) | (unsigned((q78<=1))<<3) | (unsigned((q62<=7))<<4)];
    d+=f15_2[(unsigned((q58<=1))<<0) | (unsigned((c<=1254))<<1) | (unsigned((raw<=423))<<2) | (unsigned((c<=1251))<<3) | (unsigned((q62<=7))<<4)];
    d+=f15_3[(unsigned((q93<=1))<<0) | (unsigned((raw<=0))<<1) | (unsigned((c<=1244))<<2) | (unsigned((c<=1251))<<3) | (unsigned((q62<=7))<<4)];
    d+=f15_4[(unsigned((q58<=1))<<0) | (unsigned((c<=1254))<<1) | (unsigned((raw<=21))<<2) | (unsigned((c<=1238))<<3) | (unsigned((q78<=1))<<4)];
    return finish(raw,d);
  }
  case 16: {
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    int d=0;
    d+=f16_0[(unsigned((q78<=1))<<0) | (unsigned((raw<=156))<<1)];
    d+=f16_1[(unsigned((q78<=1))<<0) | (unsigned((raw<=156))<<1)];
    return finish(raw,d);
  }
  case 17: {
    const uint16_t q70=uint16_t(clip(lw+lh));
    const uint16_t q71=uint16_t(clip(aw+ah));
    int d=0;
    d+=f17_0[(unsigned((q70<=8))<<0) | (unsigned((raw<=39))<<1) | (unsigned((c<=1309))<<2) | (unsigned((raw<=12))<<3) | (unsigned((q70<=10))<<4)];
    d+=f17_1[(unsigned((q70<=8))<<0) | (unsigned((raw<=34))<<1) | (unsigned((c<=1309))<<2) | (unsigned((q71<=9))<<3) | (unsigned((raw<=195))<<4)];
    d+=f17_2[(unsigned((q70<=7))<<0) | (unsigned((raw<=195))<<1) | (unsigned((q71<=7))<<2) | (unsigned((c<=1318))<<3) | (unsigned((c<=1322))<<4)];
    d+=f17_3[(unsigned((q71<=9))<<0) | (unsigned((raw<=34))<<1) | (unsigned((c<=1322))<<2) | (unsigned((raw<=141))<<3) | (unsigned((q70<=10))<<4)];
    return finish(raw,d);
  }
  case 19: {
    const uint16_t q48=uint16_t(this->a.lw0);
    const uint16_t q62=uint16_t(evidence.thin[0]);
    const uint16_t q63=uint16_t(evidence.thin[1]);
    const uint16_t q93=uint16_t(evidence.support[1]);
    int d=0;
    d+=f19_0[(unsigned((q93<=1))<<0) | (unsigned((c<=1343))<<1) | (unsigned((q62<=5))<<2) | (unsigned((raw<=60))<<3) | (unsigned((c<=1344))<<4)];
    d+=f19_1[(unsigned((q48<=6))<<0) | (unsigned((q93<=1))<<1) | (unsigned((c<=1343))<<2) | (unsigned((q62<=5))<<3) | (unsigned((c<=1261))<<4)];
    d+=f19_2[(unsigned((q48<=6))<<0) | (unsigned((raw<=358))<<1) | (unsigned((c<=1262))<<2) | (unsigned((c<=1261))<<3) | (unsigned((q62<=5))<<4)];
    d+=f19_3[(unsigned((q48<=6))<<0) | (unsigned((raw<=217))<<1) | (unsigned((c<=1291))<<2) | (unsigned((c<=1262))<<3) | (unsigned((q62<=6))<<4)];
    d+=f19_4[(unsigned((q93<=1))<<0) | (unsigned((c<=1343))<<1) | (unsigned((raw<=164))<<2) | (unsigned((c<=1259))<<3) | (unsigned((q63<=3))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 3 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=3;
const unsigned identity=0xCF03u;
const char revision[]="E10-M1-ST1 id=03 module=F scope=-1 run=F";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={20,2,6,-31,22,6,11,-14,24,-30,-7,-26,7,-2,-4,-15,0,0,0,0,24,13,10,-4,0,0,0,0,15,1,3,-8};
constexpr int8_t f0_1[]={29,18,20,-3,11,4,7,-3,0,14,0,-11,0,5,0,0,0,0,-4,-8,0,0,4,2,0,0,0,-54,0,0,0,-6};
constexpr int8_t f0_2[]={8,3,13,0,9,6,3,6,-1,3,-2,-8,7,-2,0,-5,-10,11,0,-4,0,4,4,0,21,35,-3,-4,3,76,3,1};
constexpr int8_t f0_3[]={8,32,0,0,1,-5,21,0,-6,5,0,9,4,-2,35,-1,1,-4,18,-2,-3,-16,7,-12,15,2,-3,62,9,-2,13,5};
constexpr int8_t f0_4[]={3,-14,-16,-39,-27,7,0,23,-1,5,4,3,0,-1,4,4,-3,-9,-11,-10,16,6,2,-2,2,1,15,-5,-5,-1,18,1};
constexpr int8_t f0_5[]={11,4,0,0,7,-6,0,-10,-1,-14,0,0,10,8,0,-2,-3,0,0,0,4,-6,-6,0,-9,-6,0,0,5,1,0,-1};
constexpr int8_t f0_6[]={-2,-2,0,0,9,3,0,0,7,4,0,0,0,-1,0,0,3,3,0,13,10,-4,9,-3,-21,10,-11,-17,1,0,5,2};
constexpr int8_t f0_7[]={5,18,21,27,2,-3,0,0,2,-34,-15,7,9,1,0,1,-17,6,28,7,-19,10,9,6,-20,-11,-2,5,8,1,0,0};
constexpr int8_t f0_8[]={0,4,-3,4,-1,2,12,6,-3,7,6,5,0,-1,-5,-4,3,2,0,-3,-7,4,1,0,4,14,-4,-12,-5,17,-1,3};
constexpr int8_t f0_9[]={0,-3,0,0,0,-6,0,0,6,6,0,9,0,-2,0,1,0,0,0,0,2,-6,0,3,10,3,0,0,-1,-6,0,-1};
constexpr int8_t f0_10[]={-4,11,0,3,15,12,2,2,12,0,1,-1,-32,10,1,-1,0,-11,0,-7,0,1,0,3,0,0,0,0,0,2,0,-1};
constexpr int8_t f1_0[]={-1,-1,22,-8,5,3,9,-2,0,0,0,-47,0,1,0,-9,0,0,25,19,0,0,30,19,0,0,0,-25,0,0,0,-5};
constexpr int8_t f1_1[]={-5,-4,5,0,0,1,0,0,0,0,5,6,0,0,0,-6,0,0,7,-6,0,0,0,-8,0,0,3,8,0,0,0,0};
constexpr int8_t f1_2[]={-7,-11,0,0,19,-28,5,-5,0,0,0,0,0,0,0,0,0,0,2,6,0,0,1,-4,0,0,-3,-2,0,0,3,1};
constexpr int8_t f2_0[]={-96,-75,-38,-27,-63,-38,-16,-2,0,0,-17,-2,0,0,-1,24,0,-45,0,-5,0,3,0,20,0,0,0,13,0,0,0,35};
constexpr int8_t f2_1[]={-12,-65,0,0,-18,-18,0,0,-15,-8,-13,15,-9,3,11,62,0,-17,0,0,0,1,0,0,0,-3,0,18,0,9,0,41};
constexpr int8_t f2_2[]={-10,-8,-4,-3,-10,8,6,32,-11,-4,-12,-2,-7,4,-14,15,0,0,-5,-1,0,0,-5,42,0,0,15,3,0,0,-24,0};
constexpr int8_t f2_3[]={-1,-18,0,-9,-25,-8,-40,-14,0,-2,7,24,-4,0,-17,2,0,0,0,0,-6,-8,-5,1,0,0,0,0,-11,1,-4,2};
constexpr int8_t f2_4[]={-34,0,0,0,-2,0,0,0,-8,-7,0,0,-16,14,0,0,-37,-14,-7,18,-13,1,-27,-1,-19,-2,-1,1,-5,4,0,1};
constexpr int8_t f2_5[]={-14,-8,-2,3,-7,-8,2,1,-30,17,-2,-1,-1,0,-2,4,0,-1,0,-1,0,0,0,16,0,9,0,-17,0,0,0,3};
constexpr int8_t f2_6[]={-5,9,-17,-14,3,-3,-2,0,-25,-9,-14,19,-1,-3,0,1,0,0,0,0,0,0,0,0,-1,0,-18,3,-8,3,0,1};
constexpr int8_t f3_0[]={-8,12,0,0,0,6,0,0,-10,3,0,0,0,6,0,0,-31,-13,-5,2,0,4,0,-11,-31,-3,11,15,0,6,0,-2};
constexpr int8_t f3_1[]={-5,-10,-6,0,-3,-5,-1,5,0,1,0,3,0,-11,0,-1,0,0,-5,1,0,0,10,9,0,0,0,3,0,0,0,0};
constexpr int8_t f3_2[]={11,23,0,1,0,0,0,0,-12,-2,-6,1,-1,-12,1,1,0,0,-5,1,0,0,0,0,0,0,0,-40,0,0,4,3};
constexpr int8_t f5_0[]={-1,-1,3,3,4,4,12,-6,14,17,-15,-30,39,11,10,-24,0,0,0,0,0,0,0,0,1,1,5,-5,16,1,3,-7};
constexpr int8_t f5_1[]={2,2,5,0,14,2,54,33,-1,-1,7,14,11,-11,5,4,0,0,0,0,6,0,37,20,0,0,0,0,2,-4,8,14};
constexpr int8_t f5_2[]={2,-2,1,5,0,0,0,0,-7,13,0,0,4,-4,18,3,0,0,-23,-24,0,0,0,0,0,0,0,0,0,0,96,43};
constexpr int8_t f5_3[]={6,0,-2,-1,-4,-11,30,-14,0,0,0,0,2,7,-6,-9,0,0,0,0,0,0,0,0,0,0,0,0,-1,0,5,-3};
constexpr int8_t f6_0[]={1,-2,23,5,2,0,-12,3,-2,3,-2,2,-10,-2,-22,13,-14,-8,50,12,2,2,12,-2,-22,12,-16,25,-10,-12,-17,-6};
constexpr int8_t f6_1[]={-1,0,0,0,-6,96,0,0,-5,16,3,-2,-32,-7,-40,-24,-1,0,0,0,22,20,0,0,6,7,3,-4,-8,-22,-5,-29};
constexpr int8_t f6_2[]={2,-2,7,1,0,0,0,0,1,2,8,-9,2,0,-12,10,-4,0,2,5,0,0,0,0,6,0,35,-1,-19,-3,1,4};
constexpr int8_t f8_0[]={23,-4,3,-15,28,9,11,2,-5,2,8,-30,2,14,-19,-15,0,0,0,0,36,-2,32,11,0,0,0,0,0,42,0,-1};
constexpr int8_t f8_1[]={20,0,7,0,0,0,0,0,15,0,8,0,0,0,2,0,2,-6,-2,-4,-5,4,7,-11,17,-5,6,3,0,14,-16,-6};
constexpr int8_t f8_2[]={10,0,2,0,7,0,12,0,0,3,14,-2,11,16,0,5,0,0,4,0,0,0,10,0,0,2,-2,-4,0,0,20,3};
constexpr int8_t f8_3[]={3,0};
constexpr int8_t f9_0[]={11,5,0,0,33,3,0,0,9,-7,0,0,41,21,0,0,-11,-1,-5,7,17,-15,-6,-32,7,3,3,-5,27,8,6,-19};
constexpr int8_t f9_1[]={4,14,0,0,-6,-13,0,0,14,-8,0,0,-3,-15,0,0,2,0,96,96,1,-4,74,34,26,8,0,0,8,-10,0,0};
constexpr int8_t f9_2[]={-2,0,-14,0,-5,-10,1,4,17,0,1,0,3,1,4,4,17,0,-6,0,7,-2,8,1,11,0,3,0,-4,-9,0,-2};
constexpr int8_t f9_3[]={-8,-29,10,-7,0,0,0,0,7,-15,-1,3,0,0,0,0,0,0,2,2,0,0,25,15,0,0,1,-2,0,0,6,30};
constexpr int8_t f9_4[]={0,0,13,19,11,-23,9,-2,-13,-19,5,0,-3,3,20,-1,-7,-10,17,2,-5,-1,5,-2,8,-11,9,7,-1,0,15,7};
constexpr int8_t f9_5[]={-17,0,10,0,0,-1,4,0,6,0,-7,0,-1,0,3,-3,-18,0,0,0,-3,7,1,-2,-6,0,-5,0,18,3,1,1};
constexpr int8_t f9_6[]={-4,1,0,0,9,-2,0,0,-17,-11,0,0,-13,1,0,0,4,1,-9,-1,3,-1,1,0,47,-4,0,0,31,7,11,14};
constexpr int8_t f10_0[]={19,2,0,0,12,7,0,0,6,-1,1,-12,6,3,7,-4,0,6,0,0,0,6,0,0,0,-15,0,-22,0,-1,0,-8};
constexpr int8_t f10_1[]={30,10,31,11,9,20,26,55,9,5,3,-12,7,3,12,0,35,-29,8,47,11,-27,14,5,-23,-10,0,-10,9,3,2,-3};
constexpr int8_t f10_2[]={-1,3,5,-4,7,-3,-8,-10,27,28,16,14,-13,-1,12,-4,-3,-1,3,2,-12,-3,0,-5,-39,-1,16,10,7,2,10,-2};
constexpr int8_t f10_3[]={17,5,-84,2,9,-1,-1,0,0,0,0,0,0,0,0,0,26,1,-11,-11,0,2,27,-2,23,-6,-34,0,26,-1,16,-1};
constexpr int8_t f10_4[]={21,1,1,0,7,-2,4,0,0,8,0,16,0,-3,0,-2,0,0,-1,-2,0,0,9,1,0,0,0,-1,0,0,0,1};
constexpr int8_t f10_5[]={9,2,-3,0,18,0,-23,0,5,-3,30,-3,54,4,-79,1,0,0,0,-2,0,0,35,1,0,0,-4,3,0,0,0,0};
constexpr int8_t f10_6[]={2,0,-11,0,-7,0,23,0,0,0,1,0,3,0,35,0,-1,0,7,0,-15,0,0,0,1,1,1,-2,6,-2,6,5};
constexpr int8_t f10_7[]={2,36,0,0,-1,5,0,0,-11,-96,-54,21,0,25,-15,2,0,21,0,0,0,6,0,0,2,-25,-15,2,0,5,-4,0};
constexpr int8_t f10_8[]={3,2,12,3,0,13,0,-36,-2,0,6,-2,0,-1,0,2,0,-1,3,-28,0,-4,0,13,1,0,1,-2,0,-1,0,1};
constexpr int8_t f10_9[]={13,0,0,0,4,0,0,0,-3,1,0,0,12,-4,0,0,-7,1,-2,-1,2,9,10,-1,19,0,-6,0,-9,-3,1,0};
constexpr int8_t f10_10[]={20,4,0,0,6,4,0,0,42,3,-2,5,-6,1,0,0,9,2,0,0,5,1,0,0,10,-4,2,0,6,6,0,0};
constexpr int8_t f10_11[]={-13,22,20,-24,23,18,2,4,-28,0,-12,12,22,-16,16,-7,3,-2,2,1,0,0,2,-3,8,-1,-1,2,-39,3,17,1};
constexpr int8_t f11_0[]={4,-9,0,0,1,10,0,0,0,0,0,0,0,0,0,0,17,-2,2,-9,50,61,11,58,0,0,-4,-15,0,0,18,-12};
constexpr int8_t f11_1[]={7,-16,-5,0,-47,-14,-30,-25,4,-5,-6,33,2,1,-1,-12,0,0,0,0,0,0,0,0,28,21,-3,-2,36,-1,12,0};
constexpr int8_t f11_2[]={14,-18,2,-4,0,0,0,0,0,-11,7,13,-19,-37,0,-3,0,0,-18,16,0,0,0,0,0,0,61,16,0,0,12,0};
constexpr int8_t f11_3[]={21,0,0,0,0,0,0,0,-2,0,-4,0,3,0,4,0,-7,5,0,0,-13,-15,0,0,0,-1,-9,7,0,-2,22,-3};
constexpr int8_t f11_4[]={1,-5,3,-3,-2,5,18,-1,1,2,-5,-5,-3,0,28,0,-3,-15,8,1,1,12,15,-2,10,27,0,6,30,6,10,-12};
constexpr int8_t f14_0[]={-3,0,0,0,-1,0,0,0,-1,0,2,0,1,0,-1,0,-4,0,0,0,2,4,0,0,6,7,-5,-1,15,14,-7,-7};
constexpr int8_t f14_1[]={-1,0,0,0,-1,0,0,0,0,1,1,1,1,8,0,-4,-4,-3,0,0,-1,8,0,0,7,17,0,0,7,2,0,0};
constexpr int8_t f15_0[]={-16,-9,0,0,-2,21,0,0,0,0,0,0,0,0,0,0,-7,-1,0,0,-5,6,0,0,-10,2,33,17,7,31,25,69};
constexpr int8_t f15_1[]={1,0,-35,0,-2,0,-22,0,-7,0,-18,0,9,0,51,0,-2,2,-5,-27,-3,3,5,8,-19,-6,3,5,-3,-1,12,15};
constexpr int8_t f15_2[]={1,0,-13,0,2,0,-9,0,2,0,-1,0,-3,0,1,0,1,2,-20,-1,1,-1,6,1,1,1,-14,13,-7,-2,0,1};
constexpr int8_t f15_3[]={-54,0,0,0,-8,-21,0,0,2,-10,0,0,11,6,0,0,-10,-13,0,0,-1,5,0,0,0,1,-19,-4,-2,0,22,48};
constexpr int8_t f15_4[]={-5,4,0,0,0,0,0,0,5,-4,-11,-3,0,0,0,-3,0,0,0,0,0,0,0,0,0,0,-5,2,0,0,1,2};
constexpr int8_t f16_0[]={3,0,12,0,3,0,10,0,3,-1,9,3,-1,-3,4,-3};
constexpr int8_t f16_1[]={1,0,5,0,2,0,4,0,1,-1,3,1,0,-2,2,-1};
constexpr int8_t f16_2[]={4,2,0,0,-5,-1,0,0,5,3,4,0,3,3,6,0};
constexpr int8_t f16_3[]={2,0};
constexpr int8_t f19_0[]={8,30,0,0,96,5,0,0,2,-2,0,0,8,-12,0,0,23,17,-6,-8,8,32,-5,-8,7,-13,0,-1,31,-21,1,-1};
constexpr int8_t f19_1[]={-9,29,-6,3,13,8,-5,-3,0,0,-9,-38,0,0,11,4,-1,0,1,-2,4,-6,1,-2,0,0,2,-10,0,0,-3,6};
constexpr int8_t f19_2[]={0,2,2,2,0,0,0,0,0,0,-1,-18,0,0,0,0,1,-3,1,-12,0,0,1,-3,0,0,20,-5,0,0,0,7};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.lw0||a.aw0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q86=uint16_t(evidence.mean[0]);
    const uint16_t q87=uint16_t(evidence.mean[1]);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f0_0[(unsigned((q91<=3))<<0) | (unsigned((q90<=3))<<1) | (unsigned((raw<=350))<<2) | (unsigned((c<=1))<<3) | (unsigned((raw<=205))<<4)];
    d+=f0_1[(unsigned((q91<=4))<<0) | (unsigned((q90<=4))<<1) | (unsigned((raw<=439))<<2) | (unsigned((q91<=2))<<3) | (unsigned((q90<=2))<<4)];
    d+=f0_2[(unsigned((q91<=4))<<0) | (unsigned((q90<=4))<<1) | (unsigned((raw<=224))<<2) | (unsigned((c<=1))<<3) | (unsigned((q86<=4))<<4)];
    d+=f0_3[(unsigned((q91<=2))<<0) | (unsigned((raw<=97))<<1) | (unsigned((q86<=11))<<2) | (unsigned((q87<=5))<<3) | (unsigned((c<=1))<<4)];
    d+=f0_4[(unsigned((q90<=2))<<0) | (unsigned((q91<=0))<<1) | (unsigned((raw<=224))<<2) | (unsigned((c<=7))<<3) | (unsigned((q86<=4))<<4)];
    d+=f0_5[(unsigned((q91<=3))<<0) | (unsigned((c<=5))<<1) | (unsigned((c<=7))<<2) | (unsigned((raw<=391))<<3) | (unsigned((q86<=4))<<4)];
    d+=f0_6[(unsigned((q86<=11))<<0) | (unsigned((raw<=112))<<1) | (unsigned((q87<=11))<<2) | (unsigned((q91<=4))<<3) | (unsigned((raw<=268))<<4)];
    d+=f0_7[(unsigned((q91<=2))<<0) | (unsigned((c<=6))<<1) | (unsigned((raw<=462))<<2) | (unsigned((q90<=3))<<3) | (unsigned((q86<=4))<<4)];
    d+=f0_8[(unsigned((q91<=0))<<0) | (unsigned((q90<=2))<<1) | (unsigned((raw<=268))<<2) | (unsigned((c<=1))<<3) | (unsigned((q86<=4))<<4)];
    d+=f0_9[(unsigned((q91<=2))<<0) | (unsigned((q91<=0))<<1) | (unsigned((c<=1))<<2) | (unsigned((raw<=149))<<3) | (unsigned((q86<=4))<<4)];
    d+=f0_10[(unsigned((q86<=11))<<0) | (unsigned((c<=5))<<1) | (unsigned((raw<=189))<<2) | (unsigned((q87<=11))<<3) | (unsigned((q86<=4))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f1_0[(unsigned((q91<=4))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=332))<<2) | (unsigned((q91<=3))<<3) | (unsigned((c<=12))<<4)];
    d+=f1_1[(unsigned((q91<=5))<<0) | (unsigned((c<=22))<<1) | (unsigned((q91<=4))<<2) | (unsigned((c<=15))<<3) | (unsigned((raw<=131))<<4)];
    d+=f1_2[(unsigned((q91<=3))<<0) | (unsigned((raw<=432))<<1) | (unsigned((c<=17))<<2) | (unsigned((raw<=220))<<3) | (unsigned((raw<=332))<<4)];
    return finish(raw,d);
  }
  case 2: {
    const uint16_t q87=uint16_t(evidence.mean[1]);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f2_0[(unsigned((q91<=2))<<0) | (unsigned((c<=26))<<1) | (unsigned((q90<=1))<<2) | (unsigned((raw<=195))<<3) | (unsigned((q91<=1))<<4)];
    d+=f2_1[(unsigned((q87<=5))<<0) | (unsigned((raw<=72))<<1) | (unsigned((q90<=2))<<2) | (unsigned((c<=26))<<3) | (unsigned((q91<=1))<<4)];
    d+=f2_2[(unsigned((q87<=5))<<0) | (unsigned((q90<=3))<<1) | (unsigned((raw<=90))<<2) | (unsigned((q91<=2))<<3) | (unsigned((q90<=0))<<4)];
    d+=f2_3[(unsigned((q91<=4))<<0) | (unsigned((c<=26))<<1) | (unsigned((raw<=401))<<2) | (unsigned((q90<=0))<<3) | (unsigned((raw<=328))<<4)];
    d+=f2_4[(unsigned((q91<=1))<<0) | (unsigned((raw<=298))<<1) | (unsigned((q90<=0))<<2) | (unsigned((c<=26))<<3) | (unsigned((raw<=362))<<4)];
    d+=f2_5[(unsigned((q90<=3))<<0) | (unsigned((raw<=195))<<1) | (unsigned((q87<=5))<<2) | (unsigned((q91<=2))<<3) | (unsigned((q90<=1))<<4)];
    d+=f2_6[(unsigned((q91<=1))<<0) | (unsigned((raw<=328))<<1) | (unsigned((c<=26))<<2) | (unsigned((q90<=3))<<3) | (unsigned((q90<=0))<<4)];
    return finish(raw,d);
  }
  case 3: {
    const uint16_t q87=uint16_t(evidence.mean[1]);
    int d=0;
    d+=f3_0[(unsigned((q87<=6))<<0) | (unsigned((c<=28))<<1) | (unsigned((q87<=0))<<2) | (unsigned((raw<=413))<<3) | (unsigned((c<=29))<<4)];
    d+=f3_1[(unsigned((q87<=6))<<0) | (unsigned((raw<=443))<<1) | (unsigned((c<=28))<<2) | (unsigned((q87<=0))<<3) | (unsigned((raw<=387))<<4)];
    d+=f3_2[(unsigned((q87<=6))<<0) | (unsigned((raw<=462))<<1) | (unsigned((c<=28))<<2) | (unsigned((c<=29))<<3) | (unsigned((raw<=268))<<4)];
    return finish(raw,d);
  }
  case 5: {
    const uint16_t q86=uint16_t(evidence.mean[0]);
    const uint16_t q87=uint16_t(evidence.mean[1]);
    int d=0;
    d+=f5_0[(unsigned((q86<=3))<<0) | (unsigned((q87<=2))<<1) | (unsigned((raw<=177))<<2) | (unsigned((c<=57))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_1[(unsigned((q87<=5))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=57))<<2) | (unsigned((q86<=4))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_2[(unsigned((q87<=5))<<0) | (unsigned((raw<=39))<<1) | (unsigned((c<=43))<<2) | (unsigned((c<=47))<<3) | (unsigned((raw<=3))<<4)];
    d+=f5_3[(unsigned((q86<=4))<<0) | (unsigned((raw<=126))<<1) | (unsigned((c<=59))<<2) | (unsigned((c<=58))<<3) | (unsigned((c<=57))<<4)];
    return finish(raw,d);
  }
  case 6: {
    const uint16_t q83=uint16_t(evidence.fillA);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f6_0[(unsigned((q90<=5))<<0) | (unsigned((raw<=47))<<1) | (unsigned((q91<=3))<<2) | (unsigned((c<=71))<<3) | (unsigned((q83<=4))<<4)];
    d+=f6_1[(unsigned((q83<=8))<<0) | (unsigned((c<=71))<<1) | (unsigned((raw<=10))<<2) | (unsigned((c<=72))<<3) | (unsigned((q91<=3))<<4)];
    d+=f6_2[(unsigned((q90<=5))<<0) | (unsigned((raw<=33))<<1) | (unsigned((c<=70))<<2) | (unsigned((c<=89))<<3) | (unsigned((q91<=3))<<4)];
    return finish(raw,d);
  }
  case 8: {
    const uint16_t q86=uint16_t(evidence.mean[0]);
    const uint16_t q89=uint16_t(evidence.strong[1]);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f8_0[(unsigned((q90<=1))<<0) | (unsigned((q91<=2))<<1) | (unsigned((raw<=337))<<2) | (unsigned((q86<=0))<<3) | (unsigned((raw<=132))<<4)];
    d+=f8_1[(unsigned((q90<=1))<<0) | (unsigned((q91<=3))<<1) | (unsigned((q86<=0))<<2) | (unsigned((raw<=337))<<3) | (unsigned((q90<=3))<<4)];
    d+=f8_2[(unsigned((q91<=2))<<0) | (unsigned((q90<=3))<<1) | (unsigned((raw<=132))<<2) | (unsigned((q89<=0))<<3) | (unsigned((q86<=0))<<4)];
    d+=f8_3[(unsigned((q91<=2))<<0)];
    return finish(raw,d);
  }
  case 9: {
    const uint16_t q86=uint16_t(evidence.mean[0]);
    const uint16_t q88=uint16_t(evidence.strong[0]);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f9_0[(unsigned((q88<=0))<<0) | (unsigned((q91<=2))<<1) | (unsigned((c<=169))<<2) | (unsigned((raw<=419))<<3) | (unsigned((q91<=4))<<4)];
    d+=f9_1[(unsigned((q90<=1))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q91<=3))<<2) | (unsigned((c<=169))<<3) | (unsigned((raw<=376))<<4)];
    d+=f9_2[(unsigned((q90<=2))<<0) | (unsigned((raw<=310))<<1) | (unsigned((q86<=12))<<2) | (unsigned((q91<=2))<<3) | (unsigned((c<=172))<<4)];
    d+=f9_3[(unsigned((q88<=1))<<0) | (unsigned((raw<=491))<<1) | (unsigned((raw<=3))<<2) | (unsigned((q91<=1))<<3) | (unsigned((raw<=447))<<4)];
    d+=f9_4[(unsigned((q90<=4))<<0) | (unsigned((c<=169))<<1) | (unsigned((q91<=5))<<2) | (unsigned((raw<=310))<<3) | (unsigned((q86<=12))<<4)];
    d+=f9_5[(unsigned((q91<=3))<<0) | (unsigned((c<=172))<<1) | (unsigned((q91<=5))<<2) | (unsigned((q86<=3))<<3) | (unsigned((raw<=247))<<4)];
    d+=f9_6[(unsigned((q91<=4))<<0) | (unsigned((q88<=0))<<1) | (unsigned((c<=171))<<2) | (unsigned((raw<=13))<<3) | (unsigned((q86<=11))<<4)];
    return finish(raw,d);
  }
  case 10: {
    const uint16_t q81=uint16_t(evidence.bandA);
    const uint16_t q82=uint16_t(evidence.fillL);
    const uint16_t q83=uint16_t(evidence.fillA);
    const uint16_t q86=uint16_t(evidence.mean[0]);
    const uint16_t q87=uint16_t(evidence.mean[1]);
    const uint16_t q88=uint16_t(evidence.strong[0]);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f10_0[(unsigned((q82<=11))<<0) | (unsigned((q91<=3))<<1) | (unsigned((raw<=362))<<2) | (unsigned((q83<=12))<<3) | (unsigned((q88<=0))<<4)];
    d+=f10_1[(unsigned((q86<=13))<<0) | (unsigned((q91<=4))<<1) | (unsigned((raw<=407))<<2) | (unsigned((q82<=14))<<3) | (unsigned((q83<=12))<<4)];
    d+=f10_2[(unsigned((q86<=10))<<0) | (unsigned((c<=761))<<1) | (unsigned((q91<=2))<<2) | (unsigned((q81<=0))<<3) | (unsigned((raw<=329))<<4)];
    d+=f10_3[(unsigned((q83<=16))<<0) | (unsigned((q90<=2))<<1) | (unsigned((raw<=407))<<2) | (unsigned((c<=716))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_4[(unsigned((q82<=14))<<0) | (unsigned((raw<=407))<<1) | (unsigned((q87<=13))<<2) | (unsigned((q90<=1))<<3) | (unsigned((raw<=281))<<4)];
    d+=f10_5[(unsigned((q83<=16))<<0) | (unsigned((q86<=13))<<1) | (unsigned((raw<=281))<<2) | (unsigned((c<=716))<<3) | (unsigned((q90<=1))<<4)];
    d+=f10_6[(unsigned((q83<=9))<<0) | (unsigned((q90<=2))<<1) | (unsigned((raw<=178))<<2) | (unsigned((c<=761))<<3) | (unsigned((q87<=13))<<4)];
    d+=f10_7[(unsigned((q81<=0))<<0) | (unsigned((q91<=1))<<1) | (unsigned((q86<=13))<<2) | (unsigned((q91<=3))<<3) | (unsigned((raw<=407))<<4)];
    d+=f10_8[(unsigned((q83<=9))<<0) | (unsigned((q90<=1))<<1) | (unsigned((q81<=0))<<2) | (unsigned((raw<=407))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_9[(unsigned((q82<=14))<<0) | (unsigned((raw<=329))<<1) | (unsigned((c<=716))<<2) | (unsigned((q83<=12))<<3) | (unsigned((raw<=362))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f10_10[(unsigned((q83<=12))<<0) | (unsigned((q90<=2))<<1) | (unsigned((raw<=329))<<2) | (unsigned((q88<=2))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_11[(unsigned((q91<=3))<<0) | (unsigned((raw<=281))<<1) | (unsigned((c<=716))<<2) | (unsigned((q81<=0))<<3) | (unsigned((q82<=14))<<4)];
    return finish(raw,d);
  }
  case 11: {
    const uint16_t q80=uint16_t(evidence.bandL);
    const uint16_t q82=uint16_t(evidence.fillL);
    const uint16_t q86=uint16_t(evidence.mean[0]);
    const uint16_t q87=uint16_t(evidence.mean[1]);
    const uint16_t q88=uint16_t(evidence.strong[0]);
    const uint16_t q89=uint16_t(evidence.strong[1]);
    int d=0;
    d+=f11_0[(unsigned((q87<=9))<<0) | (unsigned((q86<=11))<<1) | (unsigned((raw<=9))<<2) | (unsigned((q88<=2))<<3) | (unsigned((q86<=14))<<4)];
    d+=f11_1[(unsigned((q89<=0))<<0) | (unsigned((q86<=5))<<1) | (unsigned((q82<=10))<<2) | (unsigned((raw<=496))<<3) | (unsigned((raw<=4))<<4)];
    d+=f11_2[(unsigned((q87<=9))<<0) | (unsigned((raw<=496))<<1) | (unsigned((q86<=11))<<2) | (unsigned((q86<=12))<<3) | (unsigned((raw<=4))<<4)];
    d+=f11_3[(unsigned((q89<=0))<<0) | (unsigned((raw<=6))<<1) | (unsigned((q86<=14))<<2) | (unsigned((raw<=496))<<3) | (unsigned((q87<=13))<<4)];
    d+=f11_4[(unsigned((q86<=5))<<0) | (unsigned((q88<=2))<<1) | (unsigned((q80<=2))<<2) | (unsigned((raw<=48))<<3) | (unsigned((q89<=0))<<4)];
    return finish(raw,d);
  }
  case 14: {
    const uint16_t q90=uint16_t(evidence.highest[0]);
    const uint16_t q91=uint16_t(evidence.highest[1]);
    int d=0;
    d+=f14_0[(unsigned((q90<=0))<<0) | (unsigned((c<=1220))<<1) | (unsigned((q91<=1))<<2) | (unsigned((c<=1221))<<3) | (unsigned((q90<=1))<<4)];
    d+=f14_1[(unsigned((q90<=0))<<0) | (unsigned((c<=1220))<<1) | (unsigned((q91<=2))<<2) | (unsigned((c<=1221))<<3) | (unsigned((raw<=143))<<4)];
    return finish(raw,d);
  }
  case 15: {
    const uint16_t q82=uint16_t(evidence.fillL);
    const uint16_t q83=uint16_t(evidence.fillA);
    const uint16_t q85=uint16_t(evidence.peaks[1]);
    const uint16_t q87=uint16_t(evidence.mean[1]);
    const uint16_t q90=uint16_t(evidence.highest[0]);
    int d=0;
    d+=f15_0[(unsigned((q83<=3))<<0) | (unsigned((raw<=5))<<1) | (unsigned((q90<=1))<<2) | (unsigned((raw<=53))<<3) | (unsigned((c<=1251))<<4)];
    d+=f15_1[(unsigned((q83<=3))<<0) | (unsigned((raw<=21))<<1) | (unsigned((q90<=3))<<2) | (unsigned((c<=1238))<<3) | (unsigned((q87<=13))<<4)];
    d+=f15_2[(unsigned((q90<=1))<<0) | (unsigned((raw<=109))<<1) | (unsigned((c<=1243))<<2) | (unsigned((q85<=3))<<3) | (unsigned((q90<=3))<<4)];
    d+=f15_3[(unsigned((q83<=3))<<0) | (unsigned((raw<=0))<<1) | (unsigned((q82<=8))<<2) | (unsigned((c<=1251))<<3) | (unsigned((raw<=423))<<4)];
    d+=f15_4[(unsigned((q90<=1))<<0) | (unsigned((raw<=109))<<1) | (unsigned((raw<=53))<<2) | (unsigned((c<=1251))<<3) | (unsigned((c<=1244))<<4)];
    return finish(raw,d);
  }
  case 16: {
    const uint16_t q82=uint16_t(evidence.fillL);
    const uint16_t q87=uint16_t(evidence.mean[1]);
    int d=0;
    d+=f16_0[(unsigned((q82<=9))<<0) | (unsigned((raw<=156))<<1) | (unsigned((q87<=10))<<2) | (unsigned((q82<=12))<<3)];
    d+=f16_1[(unsigned((q82<=9))<<0) | (unsigned((raw<=156))<<1) | (unsigned((q87<=10))<<2) | (unsigned((q82<=12))<<3)];
    if (shortPath) return finish(raw,d);
    d+=f16_2[(unsigned((q87<=10))<<0) | (unsigned((q82<=9))<<1) | (unsigned((raw<=156))<<2) | (unsigned((q82<=12))<<3)];
    d+=f16_3[(unsigned((q87<=10))<<0)];
    return finish(raw,d);
  }
  case 19: {
    const uint16_t q83=uint16_t(evidence.fillA);
    const uint16_t q86=uint16_t(evidence.mean[0]);
    int d=0;
    d+=f19_0[(unsigned((q86<=0))<<0) | (unsigned((c<=1343))<<1) | (unsigned((raw<=60))<<2) | (unsigned((q83<=12))<<3) | (unsigned((c<=1344))<<4)];
    d+=f19_1[(unsigned((q86<=0))<<0) | (unsigned((c<=1343))<<1) | (unsigned((raw<=217))<<2) | (unsigned((c<=1259))<<3) | (unsigned((q83<=12))<<4)];
    d+=f19_2[(unsigned((q86<=0))<<0) | (unsigned((raw<=58))<<1) | (unsigned((c<=1343))<<2) | (unsigned((raw<=26))<<3) | (unsigned((c<=1344))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 4 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=4;
const unsigned identity=0xCF04u;
const char revision[]="E10-M1-ST1 id=04 module=V scope=-1 run=V";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={24,-22,-1,-57,-8,-19,-12,-54,42,0,20,-34,6,-22,0,-40,17,11,12,-12,-9,-15,-12,-24,20,11,29,-17,13,-9,2,-17};
constexpr int8_t f0_1[]={0,-28,0,0,32,-8,0,0,0,-25,0,-55,16,-4,-1,-25,0,28,0,0,96,57,0,0,0,-28,0,-50,11,-3,7,-11};
constexpr int8_t f0_2[]={16,-3,-4,1,22,-17,15,-24,2,-31,-5,-8,10,-53,-17,-36,6,2,-5,12,1,-29,-7,-26,1,-12,0,7,0,-40,9,-23};
constexpr int8_t f0_3[]={-5,0,4,11,37,0,3,-27,-3,-27,-9,-32,9,0,3,-35,11,11,12,16,57,0,63,2,8,13,-2,-27,40,-6,5,-32};
constexpr int8_t f0_4[]={-9,2,-52,0,-8,0,-22,27,1,8,-12,-25,13,30,-8,-25,-44,0,-4,-7,-6,-35,-1,-31,-2,0,-15,-18,16,25,2,-36};
constexpr int8_t f0_5[]={1,0,9,0,3,-8,-13,0,8,-19,14,0,-14,-18,-25,-14,-3,-12,13,-4,4,3,7,-9,3,-1,17,-13,-2,3,-10,-21};
constexpr int8_t f0_6[]={-57,-7,-6,1,7,-3,-11,6,4,-18,29,13,0,-12,-13,-6,-48,-20,-1,-10,0,0,24,9,-31,-8,-3,3,-10,-41,-28,-6};
constexpr int8_t f0_7[]={33,0,10,9,26,-3,-9,-4,0,0,2,-9,0,2,5,2,13,0,15,11,45,-22,-2,8,0,0,-2,-7,0,0,1,-3};
constexpr int8_t f0_8[]={-8,3,-12,-36,-1,2,-4,6,9,28,-9,-23,0,2,-23,2,13,31,-35,-41,5,5,-11,12,32,29,11,13,-9,-9,-35,-5};
constexpr int8_t f0_9[]={10,-12,9,5,0,8,0,7,-8,-34,9,-14,-11,-2,17,-7,0,0,-2,-2,0,0,0,1,0,0,4,-11,0,0,1,1};
constexpr int8_t f0_10[]={-6,0,-16,0,2,2,-27,-2,7,0,9,8,1,3,-14,-2,-6,-4,0,-4,-3,16,-15,-7,5,3,-14,5,-20,-4,-7,-6};
constexpr int8_t f0_11[]={-5,0,19,0,26,3,-1,0,2,0,-10,0,-2,-10,6,2,10,0,62,0,-26,0,0,0,-3,0,-22,0,2,-7,10,0};
constexpr int8_t f1_0[]={2,-8,6,-12,45,45,5,-1,9,-4,6,-11,-7,-3,-22,-24,8,-29,8,-12,30,2,-44,-41,12,0,8,0,-15,-13,-31,-32};
constexpr int8_t f1_1[]={-7,-10,3,-12,-3,-4,8,-13,0,0,28,23,0,0,-6,-6,-3,4,8,-16,0,7,6,-12,0,0,-5,5,0,0,-22,-29};
constexpr int8_t f1_2[]={-8,-10,15,4,2,9,0,-8,0,0,1,3,0,0,3,3,-3,-2,12,-1,-1,8,7,-4,0,0,-20,-24,0,0,-26,-33};
constexpr int8_t f1_3[]={-7,-3,-13,13,-5,3,-13,2,10,6,-3,16,-77,-30,-1,1,-10,-2,-12,9,0,3,-10,-2,-28,-21,-2,2,-16,-46,-16,-13};
constexpr int8_t f1_4[]={-10,-48,1,-12,-19,-43,-4,-7,0,0,2,-10,0,0,4,-13,-3,-26,-1,-10,1,-50,-1,8,0,0,6,2,0,0,-4,-6};
constexpr int8_t f1_5[]={-1,2,17,13,-8,0,-34,-14,-2,2,-26,5,1,3,2,-25,-4,1,8,19,-23,4,9,0,-15,4,1,-9,4,-2,-20,-8};
constexpr int8_t f1_6[]={-20,-3,0,0,-6,7,0,0,20,0,-31,10,3,0,-11,-16,-4,2,0,0,4,-1,0,0,20,-5,-12,5,13,-1,-14,-2};
constexpr int8_t f1_7[]={-29,3,2,0,-29,-3,21,-3,4,9,-34,2,-30,-13,-3,-18,0,12,-19,-7,-26,-5,10,5,0,-25,0,6,0,-11,-30,-3};
constexpr int8_t f1_8[]={-9,-12,9,-4,2,-47,-21,3,12,-9,12,-3,25,-26,41,96,1,-1,10,0,9,-17,26,5,4,-10,-10,0,-11,8,15,21};
constexpr int8_t f1_9[]={9,-2,15,6,16,-3,3,-31,9,-1,19,1,-18,-7,0,33,-9,1,-2,5,-3,1,48,4,-2,0,35,15,8,-1,15,-12};
constexpr int8_t f1_10[]={-2,-30,-4,2,3,-60,2,-15,9,-24,3,4,-19,37,-3,-12,20,-35,-3,-13,-4,-13,3,-1,16,-5,11,-20,-3,0,-1,4};
constexpr int8_t f1_11[]={-4,6,13,-32,-4,-2,-35,1,6,-4,0,9,17,-2,-8,1,1,1,-49,-1,4,0,-40,-16,1,-12,-5,7,18,0,-7,-2};
constexpr int8_t f2_0[]={-18,5,-48,19,-34,-9,-14,15,-28,27,4,47,-20,-6,6,26,-14,18,-26,30,-22,7,3,33,3,39,-12,65,1,-1,15,33};
constexpr int8_t f2_1[]={6,13,-22,38,0,-20,0,0,1,21,-28,56,0,-2,0,26,-16,0,-14,-2,0,0,0,0,-2,10,0,52,0,19,0,37};
constexpr int8_t f2_2[]={-21,0,21,0,-7,0,-9,0,-19,0,28,0,-34,0,-10,28,-18,0,-1,0,8,0,8,0,-11,-29,-3,-2,-9,19,5,53};
constexpr int8_t f2_3[]={9,-6,23,30,-9,-9,-25,-1,-11,-5,-7,25,-8,10,-23,27,1,0,12,16,-26,-7,-18,-4,12,7,3,13,-7,2,3,18};
constexpr int8_t f2_4[]={2,0,0,0,7,1,-10,0,-12,28,0,0,0,35,-14,7,-1,0,0,0,7,0,-9,0,-3,38,0,0,15,50,-5,9};
constexpr int8_t f2_5[]={5,0,6,0,26,0,-6,0,-4,0,25,0,9,0,9,0,-4,16,27,42,16,0,11,0,0,39,17,29,0,32,-8,19};
constexpr int8_t f2_6[]={-5,7,19,28,0,6,1,16,2,17,-1,23,-1,20,-4,5,-6,-39,2,24,-4,-1,-4,7,-2,-10,12,23,-2,13,3,9};
constexpr int8_t f2_7[]={1,0,5,0,-13,0,1,0,-3,-3,10,0,4,41,16,-29,-4,0,-7,0,-9,0,9,0,1,-41,16,10,-2,24,-5,-33};
constexpr int8_t f2_8[]={6,-24,-10,-4,10,7,4,5,9,-5,-2,-3,-5,-18,4,-4,0,0,-25,23,0,0,-7,-2,0,0,11,11,0,0,1,-1};
constexpr int8_t f2_9[]={5,20,6,-64,12,4,25,-2,-5,1,16,13,-2,7,-11,36,-3,5,-10,10,4,17,-4,2,-1,13,11,21,-1,3,0,7};
constexpr int8_t f2_10[]={-1,5,12,-10,-3,-5,0,-3,12,0,1,0,9,0,-3,0,-5,20,5,-3,6,21,3,-5,-4,1,-1,1,2,0,-1,5};
constexpr int8_t f2_11[]={4,1,-7,3,-37,5,-3,22,8,7,-7,4,-5,2,-17,-8,1,-8,-22,2,-17,2,23,1,6,-2,-4,3,-1,0,-1,0};
constexpr int8_t f3_0[]={-44,4,11,47,12,29,36,55,-70,-75,-57,-29,-47,-36,-13,-2,-41,5,-15,29,-12,-12,-6,12,-26,0,7,26,0,-1,5,16};
constexpr int8_t f3_1[]={-43,-19,-7,-10,-16,25,6,-25,0,4,0,-20,0,23,0,-24,-12,10,1,17,0,25,9,31,-22,-5,-2,0,-7,20,0,7};
constexpr int8_t f3_2[]={-3,9,-3,-7,-12,5,-6,-8,-4,36,-10,0,-18,4,-3,4,-5,-1,4,1,-8,-8,6,-6,17,27,-1,10,21,-37,0,2};
constexpr int8_t f3_3[]={9,4,4,18,-71,-6,-54,5,0,-8,0,17,0,-2,-28,-2,55,17,22,43,-53,-7,-42,-1,0,-2,0,1,0,9,-56,6};
constexpr int8_t f3_4[]={4,22,5,7,7,2,0,-8,-12,-19,18,1,4,8,6,-28,-19,4,-12,-4,-3,11,-1,1,-1,14,-9,1,8,12,-13,1};
constexpr int8_t f3_5[]={30,24,-30,-25,0,0,0,-7,3,1,7,2,0,4,0,-2,24,23,-44,-61,12,17,-16,-30,13,-6,-27,3,14,24,-46,-56};
constexpr int8_t f3_6[]={-4,-3,8,-5,-8,-8,4,-4,15,8,0,-3,-5,-8,1,-1,-3,3,15,-1,-10,-10,5,13,22,-8,0,-16,5,-12,10,1};
constexpr int8_t f3_7[]={-13,-23,-22,2,8,20,-16,17,-47,-1,-30,3,0,-39,-33,-6,0,4,6,-1,0,31,0,6,0,-16,0,1,0,-9,0,4};
constexpr int8_t f3_8[]={5,3,23,2,25,14,7,3,-52,-24,23,1,3,-2,-12,-11,21,9,-2,7,-8,22,7,-1,-31,-1,-2,1,3,17,12,0};
constexpr int8_t f3_9[]={-20,10,14,26,6,-14,0,0,2,-25,-7,-10,0,-24,-2,0,-13,-11,12,-6,1,-13,-56,-6,7,-4,12,5,0,-13,3,-2};
constexpr int8_t f3_10[]={-12,10,0,40,0,0,0,0,-41,-6,0,-29,0,0,0,0,0,-4,0,8,0,6,0,0,0,2,0,5,0,-4,0,-3};
constexpr int8_t f3_11[]={-11,-3,8,-1,3,14,0,-7,5,4,1,-7,2,13,1,-6,-7,5,5,23,-1,10,1,1,13,-7,-3,-23,-3,-11,1,-5};
constexpr int8_t f4_0[]={5,-8,-7,-24,23,-5,2,-28,-1,9,-11,-30,-12,-6,-21,-38,7,-1,1,-13,25,0,25,-6,0,1,-19,-37,-11,-12,-6,-56};
constexpr int8_t f4_1[]={2,-1,-4,-6,10,3,2,-12,0,5,-17,-2,-5,6,-11,-45,0,0,0,0,30,-11,37,-10,0,0,0,0,0,29,14,-52};
constexpr int8_t f4_2[]={2,0,4,0,5,0,11,0,1,26,-3,-3,-1,0,-1,-22,-1,0,-13,0,-8,0,14,0,7,-1,-3,-32,5,0,3,-42};
constexpr int8_t f4_3[]={1,-4,0,0,2,-13,0,0,0,3,0,0,1,7,0,0,0,-4,2,-6,7,-9,2,34,0,-5,2,-8,0,-5,14,-40};
constexpr int8_t f4_4[]={-24,-2,0,-6,2,-41,1,10,10,0,0,-1,5,0,4,-18,-17,27,1,-1,-31,16,-2,-8,8,0,1,2,-7,0,4,-18};
constexpr int8_t f4_5[]={5,-13,0,6,0,8,0,-7,3,10,-70,14,-4,-17,-13,1,10,0,13,-1,12,40,-3,-18,-1,12,-1,0,-1,3,4,-1};
constexpr int8_t f4_6[]={2,0,-2,0,0,0,0,0,0,0,-4,0,-3,0,4,0,16,21,10,1,14,-10,0,-1,42,13,16,45,-3,-35,-1,-3};
constexpr int8_t f4_7[]={0,-3,-2,0,2,-1,0,1,0,6,-16,13,-3,-1,-4,-4,7,-7,-8,4,-2,1,6,-1,8,4,4,0,-9,-3,26,1};
constexpr int8_t f4_8[]={-21,5,-20,-1,-6,-2,-29,-2,10,5,0,-22,-6,1,-34,0,0,1,0,7,0,-5,0,0,0,-3,0,-42,0,5,0,-1};
constexpr int8_t f4_9[]={-3,1,4,-3,3,3,18,-4,0,0,8,0,0,0,-17,4,-1,0,1,-1,1,-2,2,-2,0,0,4,-1,0,0,-1,2};
constexpr int8_t f4_10[]={-1,0,-1,0,-5,0,0,0,-7,0,26,14,18,1,-26,-1,-4,7,29,0,-5,-4,0,0,-30,-8,-18,-4,23,10,-40,-12};
constexpr int8_t f4_11[]={-5,0,-19,-1,0,0,0,42,-1,1,-35,4,33,15,0,-3,0,0,0,0,0,39,0,11,0,-8,0,1,0,-10,0,-12};
constexpr int8_t f5_0[]={-21,-12,-1,4,-18,-10,-2,17,-36,-5,-7,15,-53,-21,-26,-5,3,2,3,7,-2,-22,-16,-3,-18,3,-3,32,-29,-13,-37,-15};
constexpr int8_t f5_1[]={-14,-17,3,-4,6,-17,3,1,-29,-29,1,-3,12,-10,9,3,8,-19,18,10,16,10,25,7,-36,-48,-6,-28,39,7,11,-10};
constexpr int8_t f5_2[]={-6,2,-13,-6,0,35,-7,14,-12,-1,-23,-12,-28,-10,-12,-23,-10,6,-9,14,4,50,9,54,-3,9,16,-7,11,22,38,-19};
constexpr int8_t f5_3[]={-3,-3,25,10,-14,7,-29,-19,4,2,6,11,-23,3,-35,-11,-9,-4,-13,-18,0,12,-24,6,-5,4,-26,2,-7,-2,-15,-12};
constexpr int8_t f5_4[]={5,6,-48,-23,0,0,-7,4,5,-3,-16,15,0,0,2,-15,-1,1,-37,-4,0,0,2,2,-11,0,-35,7,0,0,-3,0};
constexpr int8_t f5_5[]={4,4,-15,-6,-5,5,-9,10,35,-2,-16,-28,-10,53,-9,37,0,0,0,0,0,0,-9,-1,0,0,0,0,6,-4,6,14};
constexpr int8_t f5_6[]={-14,13,-1,-3,10,-1,0,-2,3,1,2,0,15,31,4,5,-23,-12,-3,5,-33,48,-6,-7,-8,-4,-1,2,-22,10,-3,5};
constexpr int8_t f5_7[]={3,-9,-6,5,4,2,-19,0,-4,-23,-33,-16,-10,-23,-20,-11,-4,1,-3,0,20,8,-8,0,-11,-7,-18,3,3,1,-2,8};
constexpr int8_t f5_8[]={1,-11,0,0,36,17,0,0,-1,5,1,-3,-37,-8,71,35,-5,-23,0,0,-18,-19,0,0,6,12,-4,-20,-27,-6,39,-24};
constexpr int8_t f5_9[]={-10,2,12,-6,1,-6,8,3,0,0,0,0,0,0,0,0,-13,12,26,13,-15,3,-18,-15,-7,-2,12,-2,5,-2,2,0};
constexpr int8_t f5_10[]={-1,-2,0,0,0,0,0,0,0,1,0,0,0,0,0,0,8,11,-38,5,0,0,-1,9,3,-14,-5,24,0,0,1,1};
constexpr int8_t f5_11[]={-2,-1,3,-3,-17,7,-10,1,2,-3,24,15,-3,3,-23,-28,-7,10,-20,47,-15,-4,-6,16,0,-1,24,-8,-2,2,6,3};
constexpr int8_t f6_0[]={-7,-7,-59,-19,0,-1,0,8,13,15,-48,-30,0,0,0,12,-2,1,-34,-9,0,0,0,11,5,6,-35,1,0,-2,0,39};
constexpr int8_t f6_1[]={3,13,0,9,0,0,0,0,-17,-6,0,0,0,0,0,0,24,45,0,0,-50,-44,0,-2,-22,15,0,-1,-37,-10,0,4};
constexpr int8_t f6_2[]={-1,-1,-24,13,-46,-24,-12,-43,15,-5,0,1,-22,-12,39,3,-4,-2,-40,2,-39,-5,-46,0,-15,2,0,-1,-24,12,-16,15};
constexpr int8_t f6_3[]={35,6,0,-14,-3,28,0,-17,-17,0,-6,1,29,-5,21,29,-37,-13,-40,1,-42,-16,-30,-32,-11,-2,-36,4,-3,3,0,29};
constexpr int8_t f6_4[]={10,-2,-8,-2,-4,-9,-9,2,-46,15,-35,-10,-41,-5,14,-4,14,-3,-13,-8,-3,0,-11,1,88,31,-22,-6,12,-2,-1,3};
constexpr int8_t f6_5[]={9,0,-28,-10,-5,-1,-18,-2,0,0,0,12,0,0,0,2,31,-1,-11,-30,-4,2,-16,18,0,22,0,61,0,-3,0,-1};
constexpr int8_t f6_6[]={-14,17,-9,-11,-17,-1,-16,3,-35,47,0,-4,5,13,12,0,-22,-19,44,2,-7,1,-7,3,-43,42,-35,-14,-3,-8,40,1};
constexpr int8_t f6_7[]={-26,20,11,-11,2,13,-26,0,-13,-26,-2,9,-4,-7,-4,2,-29,-11,5,3,0,1,-28,3,-23,-10,2,1,14,-4,-3,3};
constexpr int8_t f6_8[]={7,-11,-3,-7,12,-8,-6,40,-11,-3,1,1,-2,-9,-6,5,23,13,21,49,-20,0,-9,-31,-13,6,0,2,49,6,-6,4};
constexpr int8_t f6_9[]={-17,16,-40,-13,-19,23,-1,21,4,5,41,-4,-16,-18,-3,-37,-17,-1,32,-1,-5,15,-21,24,-11,1,9,0,58,-6,-25,0};
constexpr int8_t f7_0[]={-43,-17,0,0,-25,-16,0,0,-11,5,-16,67,-10,-1,-23,17,-27,1,0,0,-9,5,0,0,-7,0,15,39,-23,-6,-48,8};
constexpr int8_t f7_1[]={-8,0,22,0,-2,-1,-15,0,7,0,40,0,1,-37,4,0,-6,0,-25,0,4,-2,-32,0,-6,0,42,0,-10,-47,-2,0};
constexpr int8_t f7_2[]={2,-5,5,2,21,-26,7,-15,-4,-3,-5,2,16,17,8,-4,-1,-13,13,-6,11,7,36,-34,7,1,7,7,-8,-24,27,-43};
constexpr int8_t f7_3[]={1,-17,0,0,1,-1,0,0,18,3,26,39,-7,-5,13,-9,-3,5,0,0,1,1,0,0,45,8,49,7,-7,-12,18,5};
constexpr int8_t f7_4[]={-3,0,-8,-1,4,0,-31,-10,5,0,-1,11,8,0,-11,-8,2,-22,-2,5,-3,0,-40,-15,-4,16,2,1,9,0,-17,-2};
constexpr int8_t f7_5[]={-7,0,-2,0,-4,0,-2,0,2,0,4,0,2,0,3,0,2,32,-4,39,4,-17,4,-15,-1,18,4,-30,-2,1,-2,-38};
constexpr int8_t f7_6[]={2,-11,3,-2,-4,-21,-11,-8,3,0,0,-2,-1,-21,2,5,-4,-11,-2,1,-2,10,-2,6,6,-7,-3,-8,0,-16,12,0};
constexpr int8_t f7_7[]={-27,0,1,0,7,0,1,0,5,0,9,0,-12,0,-6,0,0,0,0,0,-7,0,1,25,0,0,0,0,2,30,0,-16};
constexpr int8_t f7_8[]={-1,-1,-8,-8,0,2,10,-56,-4,-13,7,-3,-1,5,-1,-35,-4,26,5,62,-3,1,16,-26,-2,-7,-1,-27,1,0,10,-37};
constexpr int8_t f7_9[]={2,1,-2,-2,-5,-4,15,6,14,1,-4,-2,-1,-5,0,2,0,2,-5,3,-16,-11,-10,9,11,2,3,8,7,0,0,1};
constexpr int8_t f7_10[]={5,3,-2,-9,-9,7,1,0,-3,11,-1,3,-3,-5,2,-1,-14,9,-10,-14,-8,6,2,8,24,31,-20,0,7,4,-2,1};
constexpr int8_t f7_11[]={-3,-3,2,1,12,20,-14,-12,3,7,-13,-2,25,-18,9,1,-1,-3,-13,2,4,5,-16,-6,1,0,-29,1,-10,17,-7,2};
constexpr int8_t f8_0[]={-37,-20,-33,10,-8,25,0,7,-39,1,-58,-52,-31,3,-39,-8,0,5,-23,-8,15,8,-14,-16,0,0,-18,1,-2,7,-30,-8};
constexpr int8_t f8_1[]={-24,-13,-44,-10,17,19,-11,3,-20,20,-12,1,25,21,-1,13,0,0,0,0,0,0,0,0,0,13,-30,-20,5,11,-19,-5};
constexpr int8_t f8_2[]={-37,11,10,-3,0,0,0,0,-7,-27,7,-36,0,0,0,0,2,-10,9,6,12,0,-11,0,7,-17,9,-40,11,0,0,-22};
constexpr int8_t f8_3[]={2,-4,44,30,1,-5,12,2,-16,-26,0,-17,8,-7,5,4,1,-22,4,-32,0,-7,-3,-6,-3,-15,-2,-16,-5,-14,0,-4};
constexpr int8_t f8_4[]={0,-17,30,-1,2,6,0,0,4,8,-1,-10,-8,0,10,-1,-9,-24,8,2,-5,-12,16,-1,6,-32,18,8,-5,2,-10,-1};
constexpr int8_t f8_5[]={7,-4,9,1,0,-2,-14,-4,-5,-12,-17,-5,27,-2,16,8,1,-4,7,-6,-14,-9,-12,-6,8,0,14,-2,18,-12,12,5};
constexpr int8_t f8_6[]={-1,-22,8,-4,4,-3,-6,-12,-8,-3,26,6,6,-11,-7,17,14,-13,8,-3,2,-17,1,1,-12,-9,-16,3,5,-5,0,-3};
constexpr int8_t f8_7[]={-7,0,3,4,-18,-7,-4,-24,-10,-2,1,15,18,-3,9,-30,-2,-13,3,-3,-17,0,-4,18,-7,-6,0,2,9,13,-6,-9};
constexpr int8_t f8_8[]={-4,-3,-14,-6,5,-4,-15,-11,5,5,1,13,12,0,-5,0,2,-16,-7,-25,24,-4,-3,-11,0,-8,-3,1,2,-2,5,0};
constexpr int8_t f9_0[]={-24,-4,0,0,-14,11,0,0,92,33,-2,-1,31,11,-1,-2,12,-21,0,0,3,-2,0,0,-6,-14,51,96,7,-1,96,27};
constexpr int8_t f9_1[]={-5,14,-8,53,7,16,-2,-2,-8,5,-9,-7,-1,-12,-2,-2,-4,-6,7,-18,8,-6,96,-8,4,-4,37,72,-4,-22,14,-8};
constexpr int8_t f9_2[]={0,-16,19,-11,9,5,17,18,-1,-4,14,22,-5,0,36,2,-6,-14,20,-10,10,-5,25,-1,-1,-24,-44,-14,2,0,32,-6};
constexpr int8_t f9_3[]={5,-3,-30,15,-61,9,-20,-4,54,-2,-19,-8,-26,-5,0,-6,5,-9,-5,10,17,0,-10,-4,27,-1,-14,13,14,0,-1,1};
constexpr int8_t f9_4[]={-20,1,-20,-8,31,-6,0,24,12,2,-24,2,1,-3,-23,3,-16,-13,-13,-4,-51,-19,-15,30,-65,13,-12,-16,13,3,-12,-4};
constexpr int8_t f9_5[]={4,0,-1,0,-2,0,0,0,-4,-86,-14,-10,-1,-2,25,27,16,0,-14,0,-5,0,12,0,-5,16,11,-17,3,-5,7,19};
constexpr int8_t f9_6[]={-8,28,-4,0,-42,11,-3,-3,57,-11,-3,-1,-3,6,-7,-11,10,-10,-23,32,-5,0,-6,25,-2,-8,7,35,2,-1,-2,9};
constexpr int8_t f9_7[]={7,19,-22,-2,0,0,0,0,-38,-10,-39,0,0,0,0,-1,12,5,-2,2,-26,-1,-17,-2,7,8,-10,-5,2,-3,7,7};
constexpr int8_t f10_0[]={8,6,-2,-9,2,-6,12,-13,12,3,-1,-18,15,-25,-19,-34,14,3,-19,-11,6,-2,-15,-6,14,1,-2,-3,4,-14,-11,-18};
constexpr int8_t f10_1[]={16,9,5,-1,9,4,-17,-10,-11,-18,-17,-10,21,6,6,1,0,5,0,-2,0,-7,0,-5,0,-17,0,-1,0,-11,0,-6};
constexpr int8_t f10_2[]={16,36,-3,41,5,30,0,-9,12,0,-1,-89,-7,-34,1,-14,6,17,-6,-96,5,5,-10,-3,17,0,5,0,-3,-30,1,-5};
constexpr int8_t f10_3[]={3,17,46,-38,-22,1,-21,-2,14,-10,1,-23,4,-3,-3,-10,4,9,-38,-39,2,-3,4,-1,8,-1,-28,8,4,1,4,-3};
constexpr int8_t f10_4[]={1,5,2,-7,-2,4,-8,9,12,21,-16,9,0,-82,-33,-35,-4,0,-7,-10,-1,1,-7,-4,-18,16,-7,-11,40,-11,4,1};
constexpr int8_t f10_5[]={-2,-9,2,-8,12,-2,13,2,1,0,4,5,-7,-8,-4,-27,-3,2,-13,-4,-7,9,13,-2,0,-1,5,0,3,0,11,-5};
constexpr int8_t f10_6[]={-4,-9,2,-1,11,7,1,0,15,4,-18,3,-47,-2,6,-5,6,2,5,-11,-3,1,2,-5,-23,-2,-3,3,-1,3,2,-2};
constexpr int8_t f10_7[]={7,-74,0,-96,9,37,-4,18,5,18,-1,-30,-8,24,2,-1,-4,8,-7,-10,7,-10,1,-11,3,18,-1,11,-5,4,1,-2};
constexpr int8_t f10_8[]={-31,-18,3,-8,11,0,-5,1,-1,8,-13,-1,-5,-2,0,1,-55,38,17,18,20,4,-3,3,-68,16,27,-3,-40,-1,-5,0};
constexpr int8_t f10_9[]={2,-2,-11,-10,-12,-14,0,45,9,-5,-2,2,10,6,3,-7,1,-1,-54,0,-2,7,27,0,0,-3,0,0,1,3,5,-3};
constexpr int8_t f10_10[]={1,-3,-4,-4,-3,39,-21,0,4,-14,-9,9,1,-16,4,-1,3,-17,11,6,-13,-9,15,-34,1,6,-11,8,11,-15,-2,2};
constexpr int8_t f10_11[]={-14,19,-1,-11,-15,0,0,13,14,-37,-1,5,-24,24,-2,1,-84,0,2,22,23,24,4,8,12,-6,-5,1,-96,5,-3,0};
constexpr int8_t f11_0[]={-19,15,-40,16,14,64,8,-7,-49,10,-17,-1,-13,-7,46,5,-44,0,-21,-1,0,-7,-12,5,-35,-1,5,-11,9,0,-2,-4};
constexpr int8_t f11_1[]={-1,8,-3,4,-10,5,8,-19,-13,11,-22,2,-2,67,-15,39,-18,4,-2,0,-13,-5,-8,-8,-27,8,-4,-6,-10,12,-3,20};
constexpr int8_t f11_2[]={-4,-30,0,0,11,59,0,0,-4,-9,0,0,-16,-3,0,0,-1,2,3,-12,33,-4,-7,-4,-24,10,8,2,12,-1,35,7};
constexpr int8_t f11_3[]={-10,-4,6,0,2,-20,10,0,10,-4,-7,5,1,29,-6,2,1,-16,-11,1,-26,-12,23,6,1,-22,-4,0,5,-2,5,-2};
constexpr int8_t f13_0[]={-2,-3,0,0,3,-5,0,0,0,-10,0,0,0,-3,0,0,-7,-4,4,-4,4,-10,-5,-16,0,-6,0,-12,0,7,0,-6};
constexpr int8_t f13_1[]={0,-2,0,0,2,-2,0,0,0,-5,0,0,0,-1,0,0,-4,-2,2,-2,2,-5,-2,-8,0,-3,0,-6,0,3,0,-3};
constexpr int8_t f13_2[]={0,0,0,0,1,-1,0,0,0,-2,0,0,0,-1,0,0,-2,-1,1,-1,1,-2,-1,-3,0,-1,0,-3,0,1,0,-1};
constexpr int8_t f14_0[]={14,0,-2,-7,14,-10,-1,-6,9,-12,-5,-2,3,-12,0,-6,5,-5,2,0,12,11,7,4,1,-14,0,-7,18,-6,2,-2};
constexpr int8_t f14_1[]={19,0,11,0,3,14,9,0,1,-15,-2,-2,2,-7,12,5,-4,0,18,0,20,0,-11,0,-10,-16,1,1,0,-1,15,0};
constexpr int8_t f14_2[]={1,0,13,33,0,0,1,-22,1,-3,7,0,0,0,-1,1,7,4,38,20,0,0,0,38,3,-1,11,6,0,0,-5,1};
constexpr int8_t f14_3[]={0,1,3,0,-11,0,-1,-3,26,-1,6,0,-2,-1,0,-1,-6,1,1,0,-3,4,-1,-4,22,-3,7,0,-12,2,14,-19};
constexpr int8_t f15_0[]={7,7,0,0,5,1,0,0,4,-13,96,27,-3,-16,-17,41,-3,0,0,0,-6,2,0,0,30,-3,96,5,4,-7,63,-19};
constexpr int8_t f15_1[]={-10,-25,0,-3,37,29,15,5,25,-5,6,4,1,-8,-3,-7,-2,0,4,-3,8,22,0,-3,21,-5,0,7,32,2,0,-11};
constexpr int8_t f15_2[]={-1,-16,3,-1,4,49,0,-6,25,-12,73,-1,24,0,0,0,1,-8,17,1,-1,10,-13,7,-7,-29,19,-1,75,-18,-23,-9};
constexpr int8_t f15_3[]={23,5,-7,-2,0,0,6,-2,59,46,40,11,-1,1,10,-10,0,0,0,0,0,0,0,0,0,8,3,-6,1,3,2,-8};
constexpr int8_t f15_4[]={1,7,0,0,4,-1,-2,-5,-3,-27,11,-13,9,-25,57,-1,-1,-2,0,-2,-1,-2,-7,-3,-3,-15,-18,22,10,3,96,18};
constexpr int8_t f15_5[]={-26,0,3,6,7,-69,2,7,0,0,28,38,0,0,-28,59,-26,0,-1,-5,23,-24,-1,8,0,0,1,-11,0,0,-6,13};
constexpr int8_t f15_6[]={10,22,50,-5,6,-20,38,-3,-7,30,2,41,2,7,21,5,-4,-4,21,0,-6,24,-30,18,3,30,3,-26,-1,0,4,20};
constexpr int8_t f15_7[]={8,-35,-12,15,-5,22,-6,-8,6,-22,-6,-3,4,18,1,0,6,-6,4,9,-8,38,-3,6,-4,-13,3,16,1,7,-1,-4};
constexpr int8_t f15_8[]={9,0,0,0,10,0,0,0,-2,14,0,0,-6,3,0,0,1,-10,3,-2,-4,39,-7,-26,-7,1,5,-12,11,-1,3,-11};
constexpr int8_t f15_9[]={5,9,0,0,3,-9,0,0,0,7,-12,19,2,3,-29,-36,8,30,0,0,-5,-11,0,0,-4,8,3,11,5,-4,9,-38};
constexpr int8_t f15_10[]={0,-5,-8,6,-15,2,4,1,0,13,-9,15,-3,4,0,4,-38,-25,6,2,4,20,-2,-8,2,-2,-1,16,-5,3,3,-5};
constexpr int8_t f15_11[]={1,1,13,23,12,-1,15,1,22,21,-17,39,14,-6,-30,-16,-13,-4,1,-18,26,-12,-1,-1,41,9,-1,3,28,-7,-7,5};
constexpr int8_t f16_0[]={3,-11,-27,2,10,5,5,-2,3,-1,1,-2,10,5,6,-3};
constexpr int8_t f16_1[]={2,-5,4,2,-18,1,2,0,1,-1,4,2,1,-1,3,-1};
constexpr int8_t f16_2[]={13,2,4,-2,4,2,5,-1,-35,8,-2,1,5,0,3,-1};
constexpr int8_t f16_3[]={2,0,2,-1};
constexpr int8_t f17_0[]={-19,-5,12,26,-27,-9,-2,33,0,1,0,37,0,8,0,42,-9,7,55,63,-41,-29,-7,-12,4,-2,-7,9,-30,-5,-12,25};
constexpr int8_t f17_1[]={-24,-3,-4,50,-11,0,33,13,68,2,-1,29,-14,5,-1,-8,17,0,28,24,-8,2,22,19,10,-6,-8,-7,-19,-5,34,25};
constexpr int8_t f17_2[]={-24,2,-17,-14,12,1,-24,66,2,0,25,10,-24,-3,13,5,12,-4,26,22,-2,10,-15,6,-4,-2,17,5,-25,-1,-8,-2};
constexpr int8_t f17_3[]={2,9,-15,-5,9,0,-6,1,0,0,8,-6,0,0,-1,3,-3,45,-21,-15,13,-18,-2,2,0,0,3,7,0,0,-2,-2};
constexpr int8_t f19_0[]={-56,-10,5,-11,-20,-5,-7,0,-31,-44,-6,-1,-24,-6,-10,5,-96,-80,-11,-18,-17,-3,-20,1,-15,2,20,26,-2,13,2,4};
constexpr int8_t f19_1[]={16,-6,10,-3,-17,-5,-14,6,0,0,-15,0,0,0,-26,-4,-50,-29,-30,-7,9,-5,-1,3,0,0,9,20,0,0,7,7};
constexpr int8_t f19_2[]={27,-1,-5,2,-17,-7,-19,-26,-35,-9,-37,-21,-7,12,-40,0,-5,-1,5,12,8,5,-13,4,-5,-7,-18,9,9,0,-29,-23};
constexpr int8_t f19_3[]={-15,-11,0,-3,-4,2,-1,3,0,0,0,0,0,0,0,0,7,10,-2,-8,26,38,-14,-5,-45,-20,3,8,-3,13,2,-3};
constexpr int8_t f19_4[]={-2,-4,22,-27,3,-7,-3,-31,-3,5,46,-23,0,-2,86,21,-3,-1,44,-13,4,2,-7,-16,1,-2,31,-30,2,0,7,-3};
constexpr int8_t f19_5[]={-12,-3,0,0,-78,-63,46,7,-35,0,0,0,-55,58,-9,-5,0,0,0,0,0,0,7,0,0,0,0,0,0,0,-14,0};
constexpr int8_t f19_6[]={2,12,-21,-7,1,-8,-1,3,0,0,1,4,0,0,-3,12,4,-1,2,5,-3,-4,13,22,0,0,2,-5,0,0,-1,0};
constexpr int8_t f19_7[]={-11,-1,-12,-5,1,33,-13,4,-13,3,7,3,-7,-2,37,0,-8,0,-8,1,-50,13,17,1,1,5,0,-3,-12,-2,3,1};
constexpr int8_t f19_8[]={-5,8,0,-2,6,-1,12,-14,-1,6,0,1,-1,10,-7,4,-4,16,5,17,2,-16,-15,6,2,1,0,-7,4,-1,-30,-10};
constexpr int8_t f19_9[]={0,10,-11,-1,0,0,0,0,-5,-24,-40,-22,-14,-17,16,0,-8,-4,-12,0,0,0,0,0,-51,46,-42,41,-62,4,2,-1};
constexpr int8_t f19_10[]={-1,6,6,-3,-2,2,1,15,1,-6,-32,-30,3,-2,23,-23,-1,0,10,-15,1,-3,-6,-4,0,2,27,5,1,4,11,16};
constexpr int8_t f19_11[]={-1,20,-5,8,6,16,96,-5,1,-10,-6,-18,2,-10,-4,-8,10,19,-32,-1,1,-29,3,18,0,4,1,-24,0,1,-7,9};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.inter && texture9[12]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[114]<=152))<<0) | (unsigned((texture9[1]<=282))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((raw<=224))<<3) | (unsigned((texture9[119]<=30))<<4)];
    d+=f0_1[(unsigned((texture9[114]<=158))<<0) | (unsigned((texture9[1]<=128))<<1) | (unsigned((texture9[109]<=15))<<2) | (unsigned((texture9[36]<=24))<<3) | (unsigned((c<=1))<<4)];
    d+=f0_2[(unsigned((texture9[46]<=129))<<0) | (unsigned((texture9[119]<=30))<<1) | (unsigned((texture9[14]<=7))<<2) | (unsigned((texture9[1]<=367))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_3[(unsigned((texture9[5]<=14))<<0) | (unsigned((texture9[114]<=161))<<1) | (unsigned((raw<=97))<<2) | (unsigned((texture9[120]<=170))<<3) | (unsigned((texture9[0]<=528))<<4)];
    d+=f0_4[(unsigned((texture9[33]<=97))<<0) | (unsigned((texture9[46]<=125))<<1) | (unsigned((texture9[20]<=6))<<2) | (unsigned((raw<=391))<<3) | (unsigned((texture9[111]<=702))<<4)];
    d+=f0_5[(unsigned((texture9[37]<=18))<<0) | (unsigned((raw<=112))<<1) | (unsigned((texture9[114]<=147))<<2) | (unsigned((texture9[32]<=110))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_6[(unsigned((texture9[0]<=594))<<0) | (unsigned((raw<=439))<<1) | (unsigned((texture9[14]<=7))<<2) | (unsigned((texture9[20]<=6))<<3) | (unsigned((texture9[41]<=29))<<4)];
    d+=f0_7[(unsigned((texture9[114]<=161))<<0) | (unsigned((texture9[36]<=24))<<1) | (unsigned((texture9[6]<=1525))<<2) | (unsigned((texture9[37]<=20))<<3) | (unsigned((texture9[0]<=386))<<4)];
    d+=f0_8[(unsigned((texture9[119]<=31))<<0) | (unsigned((texture9[34]<=74))<<1) | (unsigned((texture9[36]<=22))<<2) | (unsigned((texture9[5]<=110))<<3) | (unsigned((raw<=112))<<4)];
    d+=f0_9[(unsigned((texture9[120]<=170))<<0) | (unsigned((c<=7))<<1) | (unsigned((texture9[114]<=152))<<2) | (unsigned((texture9[41]<=29))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_10[(unsigned((texture9[0]<=594))<<0) | (unsigned((texture9[2]<=176))<<1) | (unsigned((texture9[46]<=125))<<2) | (unsigned((raw<=205))<<3) | (unsigned((texture9[43]<=28))<<4)];
    d+=f0_11[(unsigned((texture9[37]<=18))<<0) | (unsigned((texture9[1]<=128))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((texture9[36]<=22))<<3) | (unsigned((c<=1))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[11]<=32))<<0) | (unsigned((texture9[112]<=830))<<1) | (unsigned((c<=14))<<2) | (unsigned((texture9[36]<=20))<<3) | (unsigned((texture9[1]<=236))<<4)];
    d+=f1_1[(unsigned((texture9[11]<=26))<<0) | (unsigned((c<=20))<<1) | (unsigned((texture9[114]<=164))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f1_2[(unsigned((texture9[24]<=0))<<0) | (unsigned((c<=22))<<1) | (unsigned((texture9[11]<=36))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[1]<=153))<<4)];
    d+=f1_3[(unsigned((texture9[22]<=716))<<0) | (unsigned((raw<=220))<<1) | (unsigned((texture9[36]<=19))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[114]<=162))<<4)];
    d+=f1_4[(unsigned((texture9[11]<=19))<<0) | (unsigned((raw<=432))<<1) | (unsigned((texture9[17]<=133))<<2) | (unsigned((raw<=332))<<3) | (unsigned((texture9[120]<=160))<<4)];
    d+=f1_5[(unsigned((texture9[113]<=808))<<0) | (unsigned((c<=13))<<1) | (unsigned((texture9[23]<=63))<<2) | (unsigned((texture9[45]<=152))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_6[(unsigned((texture9[11]<=45))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[45]<=158))<<2) | (unsigned((c<=21))<<3) | (unsigned((texture9[6]<=1890))<<4)];
    d+=f1_7[(unsigned((texture9[114]<=176))<<0) | (unsigned((texture9[11]<=45))<<1) | (unsigned((c<=15))<<2) | (unsigned((texture9[7]<=25))<<3) | (unsigned((raw<=131))<<4)];
    d+=f1_8[(unsigned((texture9[39]<=34))<<0) | (unsigned((texture9[42]<=33))<<1) | (unsigned((c<=12))<<2) | (unsigned((raw<=103))<<3) | (unsigned((texture9[1]<=661))<<4)];
    d+=f1_9[(unsigned((texture9[32]<=129))<<0) | (unsigned((c<=12))<<1) | (unsigned((texture9[23]<=63))<<2) | (unsigned((texture9[17]<=133))<<3) | (unsigned((texture9[113]<=1058))<<4)];
    d+=f1_10[(unsigned((texture9[1]<=121))<<0) | (unsigned((texture9[22]<=716))<<1) | (unsigned((c<=20))<<2) | (unsigned((texture9[11]<=32))<<3) | (unsigned((raw<=332))<<4)];
    d+=f1_11[(unsigned((texture9[112]<=830))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[113]<=808))<<2) | (unsigned((raw<=332))<<3) | (unsigned((texture9[36]<=20))<<4)];
    return finish(raw,d);
  }
  case 2: {
    int d=0;
    d+=f2_0[(unsigned((texture9[47]<=146))<<0) | (unsigned((texture9[1]<=97))<<1) | (unsigned((texture9[121]<=33))<<2) | (unsigned((texture9[114]<=143))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_1[(unsigned((texture9[114]<=149))<<0) | (unsigned((texture9[14]<=3))<<1) | (unsigned((texture9[38]<=11))<<2) | (unsigned((texture9[1]<=223))<<3) | (unsigned((texture9[42]<=33))<<4)];
    d+=f2_2[(unsigned((texture9[3]<=6))<<0) | (unsigned((texture9[114]<=155))<<1) | (unsigned((texture9[20]<=250))<<2) | (unsigned((texture9[3]<=462))<<3) | (unsigned((texture9[32]<=122))<<4)];
    d+=f2_3[(unsigned((texture9[14]<=14))<<0) | (unsigned((texture9[38]<=19))<<1) | (unsigned((texture9[37]<=21))<<2) | (unsigned((texture9[1]<=560))<<3) | (unsigned((texture9[120]<=164))<<4)];
    d+=f2_4[(unsigned((texture9[10]<=3))<<0) | (unsigned((texture9[38]<=11))<<1) | (unsigned((texture9[38]<=17))<<2) | (unsigned((texture9[5]<=67))<<3) | (unsigned((texture9[0]<=458))<<4)];
    d+=f2_5[(unsigned((texture9[10]<=3))<<0) | (unsigned((texture9[11]<=9))<<1) | (unsigned((texture9[0]<=277))<<2) | (unsigned((texture9[37]<=20))<<3) | (unsigned((texture9[3]<=462))<<4)];
    d+=f2_6[(unsigned((texture9[3]<=27))<<0) | (unsigned((texture9[32]<=110))<<1) | (unsigned((texture9[121]<=33))<<2) | (unsigned((raw<=328))<<3) | (unsigned((texture9[42]<=33))<<4)];
    d+=f2_7[(unsigned((texture9[5]<=2))<<0) | (unsigned((raw<=72))<<1) | (unsigned((texture9[114]<=146))<<2) | (unsigned((texture9[33]<=131))<<3) | (unsigned((texture9[119]<=31))<<4)];
    d+=f2_8[(unsigned((texture9[5]<=67))<<0) | (unsigned((texture9[37]<=21))<<1) | (unsigned((texture9[110]<=881))<<2) | (unsigned((raw<=401))<<3) | (unsigned((texture9[37]<=18))<<4)];
    d+=f2_9[(unsigned((texture9[11]<=9))<<0) | (unsigned((texture9[14]<=17))<<1) | (unsigned((texture9[110]<=955))<<2) | (unsigned((texture9[3]<=462))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f2_10[(unsigned((texture9[38]<=11))<<0) | (unsigned((texture9[121]<=33))<<1) | (unsigned((texture9[0]<=458))<<2) | (unsigned((texture9[42]<=32))<<3) | (unsigned((texture9[14]<=76))<<4)];
    d+=f2_11[(unsigned((texture9[114]<=158))<<0) | (unsigned((raw<=298))<<1) | (unsigned((texture9[10]<=245))<<2) | (unsigned((texture9[1]<=560))<<3) | (unsigned((texture9[37]<=21))<<4)];
    return finish(raw,d);
  }
  case 3: {
    int d=0;
    d+=f3_0[(unsigned((texture9[34]<=95))<<0) | (unsigned((texture9[1]<=349))<<1) | (unsigned((texture9[109]<=4))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[37]<=22))<<4)];
    d+=f3_1[(unsigned((texture9[114]<=147))<<0) | (unsigned((raw<=413))<<1) | (unsigned((texture9[15]<=109))<<2) | (unsigned((texture9[120]<=150))<<3) | (unsigned((texture9[44]<=158))<<4)];
    d+=f3_2[(unsigned((texture9[111]<=1183))<<0) | (unsigned((texture9[37]<=20))<<1) | (unsigned((texture9[0]<=404))<<2) | (unsigned((texture9[1]<=245))<<3) | (unsigned((c<=28))<<4)];
    d+=f3_3[(unsigned((texture9[36]<=24))<<0) | (unsigned((texture9[10]<=85))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[37]<=21))<<3) | (unsigned((raw<=387))<<4)];
    d+=f3_4[(unsigned((texture9[1]<=127))<<0) | (unsigned((texture9[121]<=31))<<1) | (unsigned((raw<=443))<<2) | (unsigned((texture9[41]<=30))<<3) | (unsigned((texture9[45]<=159))<<4)];
    d+=f3_5[(unsigned((texture9[36]<=24))<<0) | (unsigned((c<=28))<<1) | (unsigned((texture9[14]<=4))<<2) | (unsigned((texture9[37]<=24))<<3) | (unsigned((texture9[20]<=9))<<4)];
    d+=f3_6[(unsigned((texture9[45]<=150))<<0) | (unsigned((texture9[1]<=468))<<1) | (unsigned((c<=29))<<2) | (unsigned((texture9[36]<=18))<<3) | (unsigned((texture9[41]<=30))<<4)];
    d+=f3_7[(unsigned((texture9[120]<=182))<<0) | (unsigned((raw<=462))<<1) | (unsigned((texture9[9]<=90))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[121]<=34))<<4)];
    d+=f3_8[(unsigned((texture9[11]<=51))<<0) | (unsigned((texture9[37]<=22))<<1) | (unsigned((texture9[45]<=159))<<2) | (unsigned((texture9[0]<=412))<<3) | (unsigned((texture9[120]<=158))<<4)];
    d+=f3_9[(unsigned((texture9[20]<=9))<<0) | (unsigned((texture9[106]<=22))<<1) | (unsigned((texture9[121]<=33))<<2) | (unsigned((texture9[45]<=167))<<3) | (unsigned((texture9[111]<=2385))<<4)];
    d+=f3_10[(unsigned((texture9[44]<=171))<<0) | (unsigned((texture9[1]<=127))<<1) | (unsigned((texture9[36]<=16))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[36]<=21))<<4)];
    d+=f3_11[(unsigned((texture9[20]<=13))<<0) | (unsigned((texture9[2]<=1049))<<1) | (unsigned((texture9[37]<=21))<<2) | (unsigned((texture9[0]<=403))<<3) | (unsigned((texture9[1]<=245))<<4)];
    return finish(raw,d);
  }
  case 4: {
    int d=0;
    d+=f4_0[(unsigned((texture9[114]<=140))<<0) | (unsigned((texture9[1]<=119))<<1) | (unsigned((raw<=206))<<2) | (unsigned((texture9[5]<=9))<<3) | (unsigned((texture9[0]<=406))<<4)];
    d+=f4_1[(unsigned((texture9[46]<=123))<<0) | (unsigned((texture9[1]<=255))<<1) | (unsigned((raw<=283))<<2) | (unsigned((texture9[5]<=2))<<3) | (unsigned((raw<=111))<<4)];
    d+=f4_2[(unsigned((texture9[33]<=85))<<0) | (unsigned((texture9[1]<=317))<<1) | (unsigned((texture9[0]<=381))<<2) | (unsigned((texture9[37]<=22))<<3) | (unsigned((raw<=312))<<4)];
    d+=f4_3[(unsigned((texture9[46]<=118))<<0) | (unsigned((texture9[5]<=2))<<1) | (unsigned((raw<=238))<<2) | (unsigned((texture9[110]<=555))<<3) | (unsigned((texture9[8]<=580))<<4)];
    d+=f4_4[(unsigned((texture9[33]<=103))<<0) | (unsigned((texture9[44]<=169))<<1) | (unsigned((texture9[46]<=119))<<2) | (unsigned((texture9[0]<=383))<<3) | (unsigned((raw<=312))<<4)];
    d+=f4_5[(unsigned((texture9[13]<=693))<<0) | (unsigned((c<=34))<<1) | (unsigned((texture9[120]<=158))<<2) | (unsigned((texture9[121]<=38))<<3) | (unsigned((raw<=439))<<4)];
    d+=f4_6[(unsigned((texture9[1]<=79))<<0) | (unsigned((texture9[121]<=38))<<1) | (unsigned((texture9[37]<=22))<<2) | (unsigned((raw<=203))<<3) | (unsigned((texture9[1]<=119))<<4)];
    d+=f4_7[(unsigned((texture9[1]<=357))<<0) | (unsigned((texture9[0]<=381))<<1) | (unsigned((texture9[120]<=155))<<2) | (unsigned((texture9[114]<=140))<<3) | (unsigned((texture9[8]<=580))<<4)];
    d+=f4_8[(unsigned((texture9[44]<=169))<<0) | (unsigned((texture9[120]<=158))<<1) | (unsigned((c<=34))<<2) | (unsigned((raw<=307))<<3) | (unsigned((texture9[1]<=119))<<4)];
    d+=f4_9[(unsigned((texture9[13]<=693))<<0) | (unsigned((raw<=307))<<1) | (unsigned((texture9[0]<=383))<<2) | (unsigned((raw<=276))<<3) | (unsigned((texture9[45]<=158))<<4)];
    d+=f4_10[(unsigned((texture9[121]<=38))<<0) | (unsigned((texture9[5]<=2))<<1) | (unsigned((texture9[0]<=381))<<2) | (unsigned((texture9[110]<=555))<<3) | (unsigned((raw<=111))<<4)];
    d+=f4_11[(unsigned((texture9[44]<=169))<<0) | (unsigned((texture9[110]<=555))<<1) | (unsigned((texture9[33]<=87))<<2) | (unsigned((texture9[114]<=137))<<3) | (unsigned((texture9[44]<=146))<<4)];
    return finish(raw,d);
  }
  case 5: {
    int d=0;
    d+=f5_0[(unsigned((texture9[121]<=33))<<0) | (unsigned((texture9[37]<=20))<<1) | (unsigned((texture9[1]<=130))<<2) | (unsigned((raw<=149))<<3) | (unsigned((c<=47))<<4)];
    d+=f5_1[(unsigned((texture9[41]<=30))<<0) | (unsigned((texture9[37]<=21))<<1) | (unsigned((texture9[0]<=382))<<2) | (unsigned((texture9[1]<=285))<<3) | (unsigned((c<=43))<<4)];
    d+=f5_2[(unsigned((texture9[45]<=154))<<0) | (unsigned((texture9[32]<=98))<<1) | (unsigned((raw<=39))<<2) | (unsigned((texture9[1]<=205))<<3) | (unsigned((texture9[0]<=354))<<4)];
    d+=f5_3[(unsigned((texture9[45]<=160))<<0) | (unsigned((texture9[106]<=43))<<1) | (unsigned((raw<=177))<<2) | (unsigned((texture9[1]<=346))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_4[(unsigned((texture9[37]<=22))<<0) | (unsigned((c<=57))<<1) | (unsigned((c<=47))<<2) | (unsigned((texture9[44]<=138))<<3) | (unsigned((texture9[121]<=33))<<4)];
    d+=f5_5[(unsigned((texture9[37]<=19))<<0) | (unsigned((texture9[1]<=230))<<1) | (unsigned((c<=59))<<2) | (unsigned((raw<=27))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_6[(unsigned((texture9[0]<=431))<<0) | (unsigned((texture9[37]<=22))<<1) | (unsigned((texture9[1]<=205))<<2) | (unsigned((texture9[43]<=29))<<3) | (unsigned((raw<=177))<<4)];
    d+=f5_7[(unsigned((texture9[44]<=149))<<0) | (unsigned((texture9[121]<=33))<<1) | (unsigned((texture9[43]<=29))<<2) | (unsigned((texture9[106]<=43))<<3) | (unsigned((c<=58))<<4)];
    d+=f5_8[(unsigned((texture9[32]<=98))<<0) | (unsigned((c<=43))<<1) | (unsigned((raw<=3))<<2) | (unsigned((c<=58))<<3) | (unsigned((texture9[106]<=43))<<4)];
    d+=f5_9[(unsigned((texture9[6]<=2578))<<0) | (unsigned((raw<=177))<<1) | (unsigned((texture9[42]<=31))<<2) | (unsigned((c<=57))<<3) | (unsigned((c<=58))<<4)];
    d+=f5_10[(unsigned((texture9[45]<=149))<<0) | (unsigned((c<=51))<<1) | (unsigned((c<=47))<<2) | (unsigned((texture9[37]<=20))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_11[(unsigned((texture9[0]<=431))<<0) | (unsigned((raw<=19))<<1) | (unsigned((texture9[120]<=153))<<2) | (unsigned((texture9[37]<=22))<<3) | (unsigned((texture9[121]<=33))<<4)];
    return finish(raw,d);
  }
  case 6: {
    int d=0;
    d+=f6_0[(unsigned((texture9[37]<=20))<<0) | (unsigned((c<=71))<<1) | (unsigned((texture9[37]<=18))<<2) | (unsigned((raw<=65))<<3) | (unsigned((texture9[42]<=33))<<4)];
    d+=f6_1[(unsigned((texture9[37]<=21))<<0) | (unsigned((texture9[37]<=19))<<1) | (unsigned((c<=79))<<2) | (unsigned((texture9[121]<=33))<<3) | (unsigned((c<=89))<<4)];
    d+=f6_2[(unsigned((texture9[37]<=21))<<0) | (unsigned((texture9[45]<=150))<<1) | (unsigned((c<=70))<<2) | (unsigned((texture9[120]<=147))<<3) | (unsigned((texture9[42]<=33))<<4)];
    d+=f6_3[(unsigned((texture9[37]<=21))<<0) | (unsigned((texture9[43]<=28))<<1) | (unsigned((raw<=33))<<2) | (unsigned((texture9[121]<=33))<<3) | (unsigned((c<=71))<<4)];
    d+=f6_4[(unsigned((texture9[37]<=20))<<0) | (unsigned((c<=86))<<1) | (unsigned((texture9[44]<=145))<<2) | (unsigned((raw<=65))<<3) | (unsigned((texture9[45]<=157))<<4)];
    d+=f6_5[(unsigned((texture9[37]<=21))<<0) | (unsigned((c<=70))<<1) | (unsigned((texture9[44]<=145))<<2) | (unsigned((texture9[37]<=18))<<3) | (unsigned((raw<=33))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f6_6[(unsigned((texture9[45]<=157))<<0) | (unsigned((c<=86))<<1) | (unsigned((texture9[44]<=145))<<2) | (unsigned((raw<=65))<<3) | (unsigned((texture9[120]<=153))<<4)];
    d+=f6_7[(unsigned((texture9[42]<=33))<<0) | (unsigned((raw<=254))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((texture9[120]<=153))<<3) | (unsigned((texture9[43]<=29))<<4)];
    d+=f6_8[(unsigned((texture9[43]<=28))<<0) | (unsigned((texture9[120]<=153))<<1) | (unsigned((raw<=65))<<2) | (unsigned((texture9[45]<=150))<<3) | (unsigned((texture9[37]<=18))<<4)];
    d+=f6_9[(unsigned((texture9[45]<=157))<<0) | (unsigned((texture9[37]<=19))<<1) | (unsigned((raw<=33))<<2) | (unsigned((c<=89))<<3) | (unsigned((texture9[44]<=145))<<4)];
    return finish(raw,d);
  }
  case 7: {
    int d=0;
    d+=f7_0[(unsigned((texture9[109]<=14))<<0) | (unsigned((raw<=16))<<1) | (unsigned((texture9[1]<=212))<<2) | (unsigned((c<=148))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f7_1[(unsigned((texture9[5]<=2))<<0) | (unsigned((c<=114))<<1) | (unsigned((texture9[45]<=158))<<2) | (unsigned((raw<=223))<<3) | (unsigned((texture9[114]<=135))<<4)];
    d+=f7_2[(unsigned((texture9[114]<=153))<<0) | (unsigned((texture9[0]<=368))<<1) | (unsigned((texture9[10]<=8))<<2) | (unsigned((c<=124))<<3) | (unsigned((raw<=92))<<4)];
    d+=f7_3[(unsigned((texture9[5]<=269))<<0) | (unsigned((c<=114))<<1) | (unsigned((texture9[45]<=164))<<2) | (unsigned((c<=118))<<3) | (unsigned((texture9[0]<=368))<<4)];
    d+=f7_4[(unsigned((texture9[46]<=102))<<0) | (unsigned((texture9[112]<=74))<<1) | (unsigned((raw<=44))<<2) | (unsigned((c<=128))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f7_5[(unsigned((texture9[5]<=2))<<0) | (unsigned((raw<=201))<<1) | (unsigned((texture9[120]<=154))<<2) | (unsigned((c<=134))<<3) | (unsigned((texture9[45]<=154))<<4)];
    d+=f7_6[(unsigned((texture9[8]<=553))<<0) | (unsigned((texture9[7]<=146))<<1) | (unsigned((c<=121))<<2) | (unsigned((raw<=201))<<3) | (unsigned((texture9[1]<=212))<<4)];
    d+=f7_7[(unsigned((texture9[5]<=2))<<0) | (unsigned((c<=149))<<1) | (unsigned((texture9[37]<=23))<<2) | (unsigned((texture9[1]<=309))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f7_8[(unsigned((texture9[46]<=102))<<0) | (unsigned((texture9[10]<=8))<<1) | (unsigned((texture9[109]<=11))<<2) | (unsigned((raw<=223))<<3) | (unsigned((c<=128))<<4)];
    d+=f7_9[(unsigned((texture9[114]<=153))<<0) | (unsigned((c<=124))<<1) | (unsigned((texture9[1]<=299))<<2) | (unsigned((texture9[110]<=1034))<<3) | (unsigned((texture9[0]<=358))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f7_10[(unsigned((texture9[110]<=1034))<<0) | (unsigned((texture9[109]<=14))<<1) | (unsigned((raw<=321))<<2) | (unsigned((texture9[120]<=154))<<3) | (unsigned((c<=128))<<4)];
    d+=f7_11[(unsigned((texture9[5]<=341))<<0) | (unsigned((texture9[7]<=146))<<1) | (unsigned((c<=118))<<2) | (unsigned((texture9[110]<=1034))<<3) | (unsigned((texture9[37]<=21))<<4)];
    return finish(raw,d);
  }
  case 8: {
    int d=0;
    d+=f8_0[(unsigned((texture9[109]<=3))<<0) | (unsigned((texture9[114]<=153))<<1) | (unsigned((texture9[42]<=33))<<2) | (unsigned((texture9[14]<=12))<<3) | (unsigned((texture9[44]<=135))<<4)];
    d+=f8_1[(unsigned((texture9[109]<=3))<<0) | (unsigned((texture9[114]<=158))<<1) | (unsigned((texture9[15]<=207))<<2) | (unsigned((texture9[37]<=21))<<3) | (unsigned((texture9[37]<=18))<<4)];
    d+=f8_2[(unsigned((texture9[14]<=4))<<0) | (unsigned((texture9[45]<=160))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((texture9[3]<=753))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f8_3[(unsigned((texture9[114]<=152))<<0) | (unsigned((texture9[2]<=251))<<1) | (unsigned((texture9[37]<=21))<<2) | (unsigned((texture9[0]<=411))<<3) | (unsigned((texture9[14]<=19))<<4)];
    d+=f8_4[(unsigned((texture9[14]<=4))<<0) | (unsigned((raw<=132))<<1) | (unsigned((texture9[44]<=135))<<2) | (unsigned((texture9[111]<=1219))<<3) | (unsigned((texture9[114]<=152))<<4)];
    d+=f8_5[(unsigned((texture9[114]<=158))<<0) | (unsigned((texture9[2]<=251))<<1) | (unsigned((texture9[7]<=43))<<2) | (unsigned((texture9[21]<=613))<<3) | (unsigned((texture9[44]<=148))<<4)];
    d+=f8_6[(unsigned((texture9[14]<=11))<<0) | (unsigned((texture9[44]<=138))<<1) | (unsigned((texture9[37]<=21))<<2) | (unsigned((texture9[0]<=411))<<3) | (unsigned((texture9[15]<=208))<<4)];
    d+=f8_7[(unsigned((texture9[14]<=4))<<0) | (unsigned((raw<=337))<<1) | (unsigned((texture9[21]<=43))<<2) | (unsigned((texture9[111]<=1219))<<3) | (unsigned((texture9[0]<=411))<<4)];
    d+=f8_8[(unsigned((texture9[45]<=145))<<0) | (unsigned((texture9[14]<=31))<<1) | (unsigned((texture9[7]<=43))<<2) | (unsigned((texture9[44]<=148))<<3) | (unsigned((texture9[111]<=2395))<<4)];
    return finish(raw,d);
  }
  case 9: {
    int d=0;
    d+=f9_0[(unsigned((texture9[37]<=18))<<0) | (unsigned((raw<=1))<<1) | (unsigned((texture9[1]<=253))<<2) | (unsigned((raw<=204))<<3) | (unsigned((texture9[0]<=796))<<4)];
    d+=f9_1[(unsigned((texture9[37]<=16))<<0) | (unsigned((raw<=3))<<1) | (unsigned((c<=171))<<2) | (unsigned((texture9[0]<=452))<<3) | (unsigned((texture9[11]<=40))<<4)];
    d+=f9_2[(unsigned((texture9[44]<=138))<<0) | (unsigned((c<=169))<<1) | (unsigned((texture9[1]<=253))<<2) | (unsigned((texture9[6]<=775))<<3) | (unsigned((texture9[37]<=18))<<4)];
    d+=f9_3[(unsigned((texture9[112]<=2212))<<0) | (unsigned((raw<=96))<<1) | (unsigned((texture9[6]<=1627))<<2) | (unsigned((texture9[37]<=18))<<3) | (unsigned((texture9[3]<=304))<<4)];
    d+=f9_4[(unsigned((texture9[112]<=2212))<<0) | (unsigned((raw<=96))<<1) | (unsigned((texture9[39]<=30))<<2) | (unsigned((texture9[44]<=149))<<3) | (unsigned((texture9[0]<=355))<<4)];
    d+=f9_5[(unsigned((texture9[37]<=16))<<0) | (unsigned((raw<=13))<<1) | (unsigned((texture9[14]<=104))<<2) | (unsigned((texture9[37]<=19))<<3) | (unsigned((texture9[119]<=30))<<4)];
    d+=f9_6[(unsigned((texture9[44]<=138))<<0) | (unsigned((raw<=3))<<1) | (unsigned((texture9[14]<=104))<<2) | (unsigned((texture9[11]<=40))<<3) | (unsigned((texture9[0]<=796))<<4)];
    d+=f9_7[(unsigned((texture9[112]<=2212))<<0) | (unsigned((raw<=310))<<1) | (unsigned((texture9[119]<=30))<<2) | (unsigned((texture9[0]<=452))<<3) | (unsigned((texture9[39]<=30))<<4)];
    return finish(raw,d);
  }
  case 10: {
    int d=0;
    d+=f10_0[(unsigned((texture9[2]<=491))<<0) | (unsigned((texture9[37]<=18))<<1) | (unsigned((texture9[114]<=152))<<2) | (unsigned((c<=761))<<3) | (unsigned((raw<=329))<<4)];
    d+=f10_1[(unsigned((texture9[14]<=204))<<0) | (unsigned((texture9[37]<=19))<<1) | (unsigned((texture9[20]<=153))<<2) | (unsigned((texture9[111]<=672))<<3) | (unsigned((texture9[14]<=73))<<4)];
    d+=f10_2[(unsigned((texture9[10]<=88))<<0) | (unsigned((texture9[45]<=163))<<1) | (unsigned((texture9[14]<=204))<<2) | (unsigned((texture9[11]<=42))<<3) | (unsigned((texture9[119]<=31))<<4)];
    d+=f10_3[(unsigned((texture9[114]<=161))<<0) | (unsigned((texture9[14]<=34))<<1) | (unsigned((texture9[45]<=163))<<2) | (unsigned((texture9[11]<=42))<<3) | (unsigned((raw<=362))<<4)];
    d+=f10_4[(unsigned((texture9[0]<=358))<<0) | (unsigned((texture9[114]<=150))<<1) | (unsigned((texture9[119]<=31))<<2) | (unsigned((texture9[21]<=19))<<3) | (unsigned((texture9[107]<=39))<<4)];
    d+=f10_5[(unsigned((texture9[37]<=18))<<0) | (unsigned((texture9[0]<=358))<<1) | (unsigned((c<=716))<<2) | (unsigned((texture9[11]<=42))<<3) | (unsigned((texture9[119]<=31))<<4)];
    d+=f10_6[(unsigned((texture9[20]<=153))<<0) | (unsigned((c<=761))<<1) | (unsigned((texture9[1]<=330))<<2) | (unsigned((texture9[107]<=39))<<3) | (unsigned((texture9[119]<=31))<<4)];
    d+=f10_7[(unsigned((texture9[7]<=15))<<0) | (unsigned((texture9[37]<=20))<<1) | (unsigned((texture9[1]<=330))<<2) | (unsigned((raw<=362))<<3) | (unsigned((texture9[114]<=161))<<4)];
    d+=f10_8[(unsigned((texture9[22]<=713))<<0) | (unsigned((texture9[37]<=20))<<1) | (unsigned((raw<=407))<<2) | (unsigned((texture9[1]<=330))<<3) | (unsigned((texture9[11]<=23))<<4)];
    d+=f10_9[(unsigned((texture9[37]<=18))<<0) | (unsigned((texture9[8]<=585))<<1) | (unsigned((raw<=178))<<2) | (unsigned((texture9[2]<=491))<<3) | (unsigned((c<=761))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f10_10[(unsigned((texture9[37]<=19))<<0) | (unsigned((texture9[1]<=330))<<1) | (unsigned((texture9[8]<=767))<<2) | (unsigned((texture9[14]<=118))<<3) | (unsigned((texture9[0]<=329))<<4)];
    d+=f10_11[(unsigned((texture9[111]<=672))<<0) | (unsigned((raw<=407))<<1) | (unsigned((texture9[1]<=330))<<2) | (unsigned((texture9[20]<=153))<<3) | (unsigned((texture9[0]<=328))<<4)];
    return finish(raw,d);
  }
  case 11: {
    int d=0;
    d+=f11_0[(unsigned((texture9[37]<=22))<<0) | (unsigned((texture9[3]<=398))<<1) | (unsigned((raw<=9))<<2) | (unsigned((texture9[32]<=121))<<3) | (unsigned((texture9[14]<=69))<<4)];
    d+=f11_1[(unsigned((texture9[37]<=21))<<0) | (unsigned((texture9[3]<=464))<<1) | (unsigned((raw<=48))<<2) | (unsigned((texture9[11]<=37))<<3) | (unsigned((texture9[32]<=121))<<4)];
    d+=f11_2[(unsigned((texture9[7]<=39))<<0) | (unsigned((texture9[37]<=21))<<1) | (unsigned((raw<=4))<<2) | (unsigned((texture9[11]<=26))<<3) | (unsigned((texture9[37]<=22))<<4)];
    d+=f11_3[(unsigned((texture9[14]<=41))<<0) | (unsigned((texture9[33]<=125))<<1) | (unsigned((texture9[11]<=32))<<2) | (unsigned((texture9[37]<=21))<<3) | (unsigned((texture9[3]<=710))<<4)];
    return finish(raw,d);
  }
  case 13: {
    int d=0;
    d+=f13_0[(unsigned((texture9[0]<=420))<<0) | (unsigned((c<=556))<<1) | (unsigned((texture9[36]<=16))<<2) | (unsigned((texture9[0]<=306))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_1[(unsigned((texture9[0]<=420))<<0) | (unsigned((c<=556))<<1) | (unsigned((texture9[36]<=16))<<2) | (unsigned((texture9[0]<=306))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_2[(unsigned((texture9[0]<=420))<<0) | (unsigned((c<=556))<<1) | (unsigned((texture9[36]<=16))<<2) | (unsigned((texture9[0]<=306))<<3) | (unsigned((c<=590))<<4)];
    return finish(raw,d);
  }
  case 14: {
    int d=0;
    d+=f14_0[(unsigned((texture9[2]<=292))<<0) | (unsigned((texture9[43]<=29))<<1) | (unsigned((texture9[0]<=336))<<2) | (unsigned((texture9[107]<=133))<<3) | (unsigned((raw<=301))<<4)];
    d+=f14_1[(unsigned((texture9[2]<=292))<<0) | (unsigned((c<=1221))<<1) | (unsigned((raw<=301))<<2) | (unsigned((texture9[7]<=636))<<3) | (unsigned((texture9[43]<=29))<<4)];
    d+=f14_2[(unsigned((texture9[107]<=133))<<0) | (unsigned((c<=1221))<<1) | (unsigned((c<=1220))<<2) | (unsigned((texture9[7]<=636))<<3) | (unsigned((texture9[0]<=336))<<4)];
    d+=f14_3[(unsigned((texture9[42]<=33))<<0) | (unsigned((texture9[110]<=187))<<1) | (unsigned((texture9[1]<=295))<<2) | (unsigned((c<=1220))<<3) | (unsigned((texture9[0]<=336))<<4)];
    return finish(raw,d);
  }
  case 15: {
    int d=0;
    d+=f15_0[(unsigned((texture9[5]<=193))<<0) | (unsigned((raw<=2))<<1) | (unsigned((texture9[119]<=31))<<2) | (unsigned((c<=1244))<<3) | (unsigned((texture9[20]<=73))<<4)];
    d+=f15_1[(unsigned((texture9[7]<=139))<<0) | (unsigned((texture9[109]<=4))<<1) | (unsigned((c<=1245))<<2) | (unsigned((texture9[17]<=152))<<3) | (unsigned((texture9[37]<=20))<<4)];
    d+=f15_2[(unsigned((texture9[7]<=27))<<0) | (unsigned((texture9[14]<=11))<<1) | (unsigned((texture9[0]<=217))<<2) | (unsigned((c<=1238))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f15_3[(unsigned((texture9[16]<=265))<<0) | (unsigned((texture9[112]<=465))<<1) | (unsigned((texture9[109]<=3))<<2) | (unsigned((c<=1244))<<3) | (unsigned((c<=1243))<<4)];
    d+=f15_4[(unsigned((texture9[10]<=392))<<0) | (unsigned((raw<=5))<<1) | (unsigned((texture9[19]<=451))<<2) | (unsigned((c<=1238))<<3) | (unsigned((texture9[119]<=31))<<4)];
    d+=f15_5[(unsigned((texture9[14]<=7))<<0) | (unsigned((raw<=423))<<1) | (unsigned((texture9[7]<=270))<<2) | (unsigned((c<=1238))<<3) | (unsigned((texture9[121]<=33))<<4)];
    d+=f15_6[(unsigned((texture9[0]<=217))<<0) | (unsigned((raw<=53))<<1) | (unsigned((texture9[1]<=353))<<2) | (unsigned((texture9[37]<=21))<<3) | (unsigned((texture9[5]<=445))<<4)];
    d+=f15_7[(unsigned((texture9[14]<=19))<<0) | (unsigned((texture9[112]<=465))<<1) | (unsigned((texture9[7]<=139))<<2) | (unsigned((texture9[0]<=535))<<3) | (unsigned((texture9[37]<=20))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f15_8[(unsigned((texture9[5]<=47))<<0) | (unsigned((c<=1243))<<1) | (unsigned((texture9[20]<=73))<<2) | (unsigned((texture9[7]<=139))<<3) | (unsigned((c<=1251))<<4)];
    d+=f15_9[(unsigned((texture9[7]<=27))<<0) | (unsigned((raw<=8))<<1) | (unsigned((texture9[43]<=29))<<2) | (unsigned((c<=1251))<<3) | (unsigned((texture9[19]<=451))<<4)];
    d+=f15_10[(unsigned((texture9[17]<=152))<<0) | (unsigned((c<=1244))<<1) | (unsigned((texture9[109]<=9))<<2) | (unsigned((texture9[0]<=535))<<3) | (unsigned((texture9[112]<=465))<<4)];
    d+=f15_11[(unsigned((texture9[121]<=33))<<0) | (unsigned((texture9[5]<=426))<<1) | (unsigned((texture9[45]<=161))<<2) | (unsigned((c<=1238))<<3) | (unsigned((texture9[112]<=465))<<4)];
    return finish(raw,d);
  }
  case 16: {
    int d=0;
    d+=f16_0[(unsigned((texture9[14]<=260))<<0) | (unsigned((texture9[5]<=297))<<1) | (unsigned((raw<=156))<<2) | (unsigned((texture9[37]<=21))<<3)];
    d+=f16_1[(unsigned((texture9[14]<=260))<<0) | (unsigned((raw<=156))<<1) | (unsigned((texture9[5]<=297))<<2) | (unsigned((texture9[37]<=21))<<3)];
    if (shortPath) return finish(raw,d);
    d+=f16_2[(unsigned((texture9[37]<=21))<<0) | (unsigned((raw<=156))<<1) | (unsigned((texture9[14]<=260))<<2) | (unsigned((texture9[5]<=297))<<3)];
    d+=f16_3[(unsigned((texture9[37]<=21))<<0) | (unsigned((raw<=156))<<1)];
    return finish(raw,d);
  }
  case 17: {
    int d=0;
    d+=f17_0[(unsigned((texture9[36]<=20))<<0) | (unsigned((raw<=34))<<1) | (unsigned((c<=1309))<<2) | (unsigned((texture9[37]<=21))<<3) | (unsigned((texture9[8]<=2131))<<4)];
    d+=f17_1[(unsigned((texture9[36]<=20))<<0) | (unsigned((raw<=15))<<1) | (unsigned((c<=1318))<<2) | (unsigned((texture9[112]<=227))<<3) | (unsigned((texture9[10]<=948))<<4)];
    d+=f17_2[(unsigned((texture9[36]<=20))<<0) | (unsigned((raw<=39))<<1) | (unsigned((c<=1308))<<2) | (unsigned((texture9[10]<=1217))<<3) | (unsigned((texture9[112]<=227))<<4)];
    d+=f17_3[(unsigned((texture9[37]<=21))<<0) | (unsigned((c<=1322))<<1) | (unsigned((texture9[10]<=1217))<<2) | (unsigned((c<=1310))<<3) | (unsigned((raw<=141))<<4)];
    return finish(raw,d);
  }
  case 19: {
    int d=0;
    d+=f19_0[(unsigned((texture9[121]<=33))<<0) | (unsigned((texture9[37]<=20))<<1) | (unsigned((raw<=358))<<2) | (unsigned((texture9[45]<=152))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_1[(unsigned((texture9[109]<=5))<<0) | (unsigned((texture9[45]<=161))<<1) | (unsigned((raw<=217))<<2) | (unsigned((texture9[45]<=142))<<3) | (unsigned((c<=1291))<<4)];
    d+=f19_2[(unsigned((texture9[109]<=3))<<0) | (unsigned((raw<=58))<<1) | (unsigned((texture9[120]<=142))<<2) | (unsigned((texture9[35]<=105))<<3) | (unsigned((c<=1344))<<4)];
    d+=f19_3[(unsigned((texture9[43]<=29))<<0) | (unsigned((raw<=217))<<1) | (unsigned((texture9[37]<=20))<<2) | (unsigned((c<=1259))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_4[(unsigned((texture9[20]<=54))<<0) | (unsigned((raw<=26))<<1) | (unsigned((texture9[43]<=29))<<2) | (unsigned((texture9[5]<=184))<<3) | (unsigned((texture9[45]<=152))<<4)];
    d+=f19_5[(unsigned((texture9[37]<=23))<<0) | (unsigned((c<=1261))<<1) | (unsigned((c<=1262))<<2) | (unsigned((texture9[45]<=161))<<3) | (unsigned((c<=1259))<<4)];
    d+=f19_6[(unsigned((texture9[7]<=33))<<0) | (unsigned((c<=1291))<<1) | (unsigned((texture9[120]<=152))<<2) | (unsigned((c<=1261))<<3) | (unsigned((texture9[37]<=19))<<4)];
    d+=f19_7[(unsigned((texture9[109]<=3))<<0) | (unsigned((c<=1343))<<1) | (unsigned((texture9[120]<=142))<<2) | (unsigned((raw<=217))<<3) | (unsigned((texture9[0]<=514))<<4)];
    d+=f19_8[(unsigned((texture9[32]<=105))<<0) | (unsigned((texture9[7]<=65))<<1) | (unsigned((texture9[40]<=29))<<2) | (unsigned((raw<=217))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_9[(unsigned((texture9[37]<=23))<<0) | (unsigned((raw<=358))<<1) | (unsigned((c<=1261))<<2) | (unsigned((c<=1262))<<3) | (unsigned((texture9[32]<=119))<<4)];
    d+=f19_10[(unsigned((texture9[20]<=54))<<0) | (unsigned((raw<=60))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((c<=1291))<<3) | (unsigned((texture9[45]<=152))<<4)];
    d+=f19_11[(unsigned((texture9[7]<=33))<<0) | (unsigned((raw<=60))<<1) | (unsigned((texture9[5]<=184))<<2) | (unsigned((texture9[45]<=166))<<3) | (unsigned((texture9[32]<=119))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 5 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=5;
const unsigned identity=0xCF05u;
const char revision[]="E10-M1-ST1 id=05 module=R scope=-1 run=R";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={-3,0,28,0,-44,-64,-5,-40,4,0,18,0,8,-20,7,-8,4,0,22,0,-32,-34,0,-18,33,0,41,0,-17,-30,18,-10};
constexpr int8_t f0_1[]={-7,-35,-3,-30,0,-2,0,-10,0,-16,12,1,0,-20,0,-10,17,-29,63,29,0,6,0,14,31,-12,24,14,0,-17,0,-11};
constexpr int8_t f0_2[]={-38,0,66,0,-9,-16,20,-40,-20,0,96,0,-5,-15,77,-11,-43,0,-10,0,14,10,26,7,-16,0,0,0,15,-6,18,-8};
constexpr int8_t f0_3[]={-5,2,15,-4,0,-23,8,-7,24,2,32,-11,0,-10,-38,-1,-8,7,1,2,0,0,-22,-6,-22,18,45,-7,0,-5,0,-3};
constexpr int8_t f0_4[]={-19,-8,-16,-5,-11,5,-3,-3,0,-31,-9,0,0,-1,-1,-4,8,-7,4,0,-5,41,8,0,0,0,31,0,0,0,8,0};
constexpr int8_t f0_5[]={-4,0,0,0,-41,7,0,0,0,1,0,0,0,-5,0,0,23,-13,0,23,-32,0,34,-1,0,1,0,-22,0,-1,0,2};
constexpr int8_t f0_6[]={0,0,-14,-3,0,-20,-4,-7,0,0,2,-28,0,0,0,20,37,39,-4,3,66,-12,1,1,0,0,2,-3,0,0,18,-2};
constexpr int8_t f0_7[]={-12,0,5,0,14,0,2,0,-9,0,2,0,0,0,-1,7,-5,18,2,0,12,28,-9,0,-21,-21,0,0,7,-2,-1,7};
constexpr int8_t f0_8[]={33,9,-4,-7,-10,-66,-10,2,-3,-19,1,5,-33,-16,7,0,0,0,-25,-12,4,0,9,-3,0,5,-1,-1,0,5,4,0};
constexpr int8_t f0_9[]={0,1,0,-27,-35,1,32,-5,11,-5,0,0,-7,5,4,5,-1,1,0,-42,-4,2,-5,0,43,-7,0,0,-6,0,9,-1};
constexpr int8_t f0_10[]={2,-9,9,5,0,0,-1,-1,18,10,0,0,0,0,-3,1,4,-6,5,1,0,0,-3,0,6,12,0,0,0,0,6,-1};
constexpr int8_t f0_11[]={4,-10,66,12,-2,3,1,0,1,-2,2,3,0,18,-1,-6,0,1,0,-4,17,-2,7,-6,0,-4,6,-17,-1,1,4,-11};
constexpr int8_t f1_0[]={-13,-8,34,-20,0,-7,0,-89,1,-14,47,5,0,-20,0,-41,-9,-2,32,-31,0,5,0,-96,11,8,44,4,0,7,0,-36};
constexpr int8_t f1_1[]={-4,-4,14,-22,4,4,20,-42,23,-7,10,0,2,1,0,-12,-7,-7,31,-15,-7,2,13,-26,28,-9,40,5,10,13,34,-15};
constexpr int8_t f1_2[]={2,12,3,-6,-7,-3,12,5,-6,18,1,-13,-7,1,13,-1,0,0,7,6,0,0,5,6,0,0,10,-13,0,0,4,-11};
constexpr int8_t f1_3[]={0,1,0,20,6,-4,-11,-31,0,0,0,-28,-2,2,10,-14,0,4,0,27,-7,7,26,-12,0,0,0,-18,8,-3,6,-9};
constexpr int8_t f1_4[]={1,-21,-5,0,-1,4,7,-5,-27,-4,-2,-5,-1,0,7,0,0,0,2,2,0,0,-1,-5,0,0,31,18,0,0,-7,-2};
constexpr int8_t f1_5[]={29,8,0,-4,4,-2,1,0,-14,25,-2,-4,-13,7,-9,-11,6,11,18,1,3,-5,2,0,-9,3,13,-9,-9,-1,5,1};
constexpr int8_t f1_6[]={37,-33,5,52,96,-30,-13,0,-4,12,-1,27,18,6,5,0,4,16,10,26,-45,34,-17,0,-1,16,0,0,2,-7,1,0};
constexpr int8_t f1_7[]={12,-18,10,1,-7,4,-37,3,-11,0,0,1,-14,-3,0,-3,12,-5,5,-3,17,4,-42,11,6,1,0,1,-8,-5,0,-15};
constexpr int8_t f1_8[]={-1,0,-3,1,1,2,-18,1,-17,-7,-23,-5,9,16,0,-19,1,-8,-16,-9,-4,4,-33,-5,-5,11,31,2,11,1,-31,-1};
constexpr int8_t f1_9[]={-8,5,10,-6,-9,4,-8,-6,0,-3,0,-2,0,2,0,-3,-8,-6,6,-5,2,26,-14,-14,0,6,0,6,0,-3,0,-1};
constexpr int8_t f1_10[]={22,0,-26,-3,-9,2,-21,11,4,0,19,1,-8,0,25,-16,0,0,0,0,-8,-5,-24,-2,0,-6,0,-2,8,2,-14,-1};
constexpr int8_t f1_11[]={0,0,-10,0,12,0,1,0,7,0,-1,0,-1,-6,1,0,0,0,0,0,-10,0,17,0,0,0,0,0,0,3,-6,42};
constexpr int8_t f2_0[]={0,-35,25,-9,0,-11,11,-3,0,-22,37,3,0,0,20,14,0,0,0,0,0,0,0,0,0,-17,60,16,0,8,72,32};
constexpr int8_t f2_1[]={0,-13,0,-18,0,44,0,13,11,-8,-2,-13,33,2,2,-8,0,-17,0,-2,0,50,0,12,10,-3,11,6,29,11,8,10};
constexpr int8_t f2_2[]={-5,3,-2,4,5,13,-3,2,-22,16,3,14,0,-22,16,29,-9,5,-3,-2,13,29,0,0,-6,5,1,6,5,9,9,6};
constexpr int8_t f2_3[]={-7,1,0,0,26,-15,0,0,0,9,0,0,0,-5,0,0,-4,1,-2,16,3,2,27,7,0,5,0,3,0,-1,0,10};
constexpr int8_t f2_4[]={6,-9,-2,0,16,-6,18,3,0,7,0,6,0,-15,0,1,4,-5,-3,1,-18,1,-2,0,0,-27,0,3,0,-20,0,1};
constexpr int8_t f2_5[]={1,-2,-1,1,9,0,1,-3,-17,4,-15,22,-6,0,-25,5,1,24,-4,0,13,0,-4,5,-2,21,2,1,3,-9,-1,-2};
constexpr int8_t f2_6[]={-4,10,4,15,-10,18,-6,38,-1,-13,0,-6,-20,0,1,2,0,4,2,12,-32,0,-3,2,0,0,-35,0,0,0,0,0};
constexpr int8_t f3_0[]={31,18,-16,-23,31,-17,16,-13,18,-5,5,-12,6,-6,13,0,61,31,-39,-14,44,-8,7,6,43,-4,-3,-3,8,-5,16,10};
constexpr int8_t f3_1[]={17,14,0,0,-39,-13,0,0,0,-11,0,0,0,-6,0,0,29,-11,18,7,-4,3,2,-4,16,-3,-1,-2,8,2,9,6};
constexpr int8_t f3_2[]={0,26,6,30,1,-14,19,1,0,7,-11,1,-2,-21,-3,-3,0,-22,0,9,-1,-5,4,-1,0,0,0,-24,1,-9,5,3};
constexpr int8_t f3_3[]={-46,7,-7,21,0,-7,0,0,2,-2,-2,2,-1,-4,-10,0,-19,-22,-8,3,0,-3,0,2,-7,-12,0,2,14,-11,-6,2};
constexpr int8_t f3_4[]={4,0,23,5,0,-27,0,-7,35,14,7,-5,0,11,0,-1,11,23,-16,13,0,13,0,-5,22,7,-11,-9,0,-1,0,1};
constexpr int8_t f3_5[]={8,0,8,0,-8,0,-3,11,5,0,-10,0,-9,6,11,-7,-2,0,-3,0,-4,1,-1,1,-8,0,-4,0,-3,0,7,2};
constexpr int8_t f3_6[]={0,-11,0,9,-12,3,0,-2,4,3,0,-6,-24,-3,0,4,20,-11,0,2,8,-3,-51,0,15,-5,0,2,-5,6,0,-1};
constexpr int8_t f3_7[]={2,0,1,5,13,0,2,6,3,-3,-3,1,4,-4,3,-3,-6,0,-1,-8,-10,0,4,4,8,-1,1,0,-17,6,5,-2};
constexpr int8_t f4_0[]={19,4,0,-8,-1,-13,37,-23,18,3,0,-8,0,-5,-27,11,5,5,-36,22,0,-6,11,0,3,0,-22,-19,-3,-1,7,-1};
constexpr int8_t f4_1[]={16,-6,29,-7,1,-2,7,1,0,0,-9,2,0,-2,5,0,0,0,-1,-21,0,0,-4,-2,0,0,0,25,0,0,13,17};
constexpr int8_t f4_2[]={-6,-11,0,0,0,0,0,0,2,3,0,0,-13,-2,0,0,-5,-1,0,0,0,0,0,0,-1,0,0,0,1,-2,5,2};
constexpr int8_t f4_3[]={5,0,-4,0,-1,-10,0,5,0,0,0,0,0,0,0,0,-5,3,-11,1,-7,-7,7,3,-10,-4,-2,7,-14,13,8,0};
constexpr int8_t f4_4[]={-3,0,6,0,2,0,3,0,-4,-3,0,-28,-4,1,35,3,1,0,7,0,0,0,-4,0,-17,4,0,-34,4,-1,36,1};
constexpr int8_t f5_0[]={11,3,7,-13,0,-8,11,-15,0,0,15,-21,0,0,37,-10,6,-11,13,-9,11,-18,20,-26,0,0,27,10,0,0,48,-13};
constexpr int8_t f5_1[]={0,4,7,-7,0,-10,4,-9,0,0,0,0,-1,4,7,-7,0,10,0,-30,0,-38,0,-34,0,0,0,0,0,6,0,-5};
constexpr int8_t f5_2[]={-5,-7,6,0,0,10,0,-28,14,4,-2,-7,0,-7,0,-8,0,0,0,0,0,0,0,0,1,-3,1,-2,0,4,0,-20};
constexpr int8_t f5_3[]={0,0,16,5,3,-8,7,5,0,0,-22,-21,0,0,96,18,1,1,-33,-19,-6,-1,-1,29,0,0,-15,6,0,0,-7,50};
constexpr int8_t f5_4[]={1,-13,-8,-12,-10,-34,6,-30,0,0,0,0,0,-10,1,3,5,-7,-24,84,54,0,-4,0,0,0,0,0,5,-7,-2,16};
constexpr int8_t f5_5[]={-1,1,13,-1,0,0,0,0,0,0,0,0,0,0,0,0,-1,3,3,-13,10,-8,-24,-40,0,0,-1,1,0,0,1,-6};
constexpr int8_t f6_0[]={35,3,-44,-53,-14,23,-21,-47,72,0,-40,-44,34,-2,14,-26,1,4,1,-42,0,-2,13,-12,41,-34,-9,-45,-1,11,73,-4};
constexpr int8_t f6_1[]={-38,0,11,-5,-36,-2,0,-22,0,0,0,0,0,0,0,0,2,0,-19,1,-43,7,-52,-9,-6,-17,0,96,-7,-46,-4,-33};
constexpr int8_t f6_2[]={-1,10,0,2,-40,-30,-40,-43,0,0,0,3,0,-29,0,-39,-1,0,-38,-1,-4,3,-45,-31,0,0,0,-1,0,12,0,-3};
constexpr int8_t f6_3[]={-30,3,0,0,0,1,0,0,0,-6,14,-1,0,-42,-29,-5,0,-2,0,0,-11,4,0,0,7,13,-23,1,-26,2,-42,-3};
constexpr int8_t f6_4[]={-12,7,3,-5,0,-3,0,2,6,-9,-43,-9,0,2,0,-2,45,3,-10,-1,0,4,0,-2,-17,16,-32,-20,0,1,0,2};
constexpr int8_t f6_5[]={38,-37,9,18,5,-38,-25,4,63,1,2,-1,17,0,-16,2,0,-9,-20,-6,18,0,-14,-40,46,-2,-29,1,-38,-2,-45,0};
constexpr int8_t f6_6[]={12,10,-4,2,-17,24,-5,2,-10,-18,11,2,3,-2,-1,4,0,0,-4,-23,0,0,39,-1,0,0,8,-12,0,0,-13,13};
constexpr int8_t f6_7[]={38,6,35,-18,20,-4,-49,0,0,0,-3,-1,0,0,-14,3,0,5,0,-28,-16,8,-22,5,0,0,-21,1,0,0,-25,1};
constexpr int8_t f6_8[]={20,-8,-42,39,0,-1,-38,2,0,6,0,-6,47,3,33,-18,23,-17,-24,27,-27,1,10,4,-9,-39,-17,-39,-12,2,6,-2};
constexpr int8_t f6_9[]={-1,7,0,0,1,9,0,0,3,-44,-5,-7,-16,-5,2,25,0,1,0,0,0,0,0,0,0,-6,0,11,0,5,0,-4};
constexpr int8_t f7_0[]={2,-3,18,23,42,24,-3,-4,2,-3,67,24,15,6,94,17,0,-6,0,96,0,40,0,0,0,-7,0,-4,0,-1,0,23};
constexpr int8_t f7_1[]={-4,-20,0,0,1,-13,1,0,-2,18,9,6,8,7,-9,-11,0,0,5,13,0,0,-6,2,0,0,2,49,0,0,5,-4};
constexpr int8_t f7_2[]={1,-1,0,0,0,0,0,0,3,-2,0,0,0,0,0,0,7,-6,0,0,-5,-4,2,-3,2,2,0,0,-13,-1,12,5};
constexpr int8_t f7_3[]={-2,-15,0,8,1,19,1,-6,0,0,4,-3,0,0,1,15,1,-7,2,2,0,6,-1,-5,0,0,-6,2,0,0,1,0};
constexpr int8_t f8_0[]={20,0,0,0,0,0,0,0,9,-21,-7,-33,0,0,0,0,20,0,0,0,5,0,0,0,13,-8,1,-22,46,18,18,-17};
constexpr int8_t f8_1[]={6,-9,-6,-17,8,11,-7,-14,0,0,0,0,0,0,0,0,-2,-9,8,-11,9,1,1,2,-13,-3,-10,-13,-4,0,10,-12};
constexpr int8_t f8_2[]={6,0,1,-5,0,0,11,-3};
constexpr int8_t f8_3[]={2,-2};
constexpr int8_t f8_4[]={-2,1};
constexpr int8_t f9_0[]={27,-12,0,0,17,16,0,0,-19,-2,0,0,12,-4,0,0,4,-2,45,96,49,-22,0,0,8,-5,96,23,18,18,0,0};
constexpr int8_t f9_1[]={0,-1,0,0,5,9,0,0,0,0,0,0,-6,1,-18,5,10,-9,0,0,-1,19,0,0,0,0,0,0,1,-5,37,22};
constexpr int8_t f9_2[]={-3,-4,7,-2,-1,28,3,6,-9,0,13,7,-9,-7,9,-6,0,6,3,-6,-6,1,-5,0,9,-11,10,-6,-13,1,-6,-5};
constexpr int8_t f9_3[]={-15,26,0,0,22,-18,1,-2,-6,-19,0,0,18,-4,0,5,3,0,0,0,18,-1,1,-2,14,-6,0,0,3,1,-6,0};
constexpr int8_t f10_0[]={0,27,11,-11,-8,-17,6,-10,0,0,0,0,0,-12,0,-6,7,-57,17,4,-3,-12,6,2,0,0,0,0,0,-9,0,-8};
constexpr int8_t f10_1[]={0,0,16,-2,0,0,-1,-2,0,0,-17,-12,0,0,6,2,14,31,15,-16,-2,-5,9,-4,-41,-20,13,-11,1,-4,6,-2};
constexpr int8_t f10_2[]={4,-3,7,5,-7,0,16,6,3,2,7,-6,-6,-2,41,-5,6,8,43,-27,-32,2,0,7,-7,-9,-21,10,-2,1,47,-6};
constexpr int8_t f10_3[]={0,-1,0,-4,-5,-2,1,1,0,0,0,0,0,1,0,-1,0,6,2,-3,-2,5,6,1,0,-7,0,-2,0,0,0,-1};
constexpr int8_t f10_4[]={32,2,-27,1,-19,-1,8,0,16,2,-14,0,18,-5,-5,0,0,-21,0,2,13,11,13,3,0,2,0,-3,0,-19,-67,2};
constexpr int8_t f10_5[]={13,1,0,0,-27,-5,0,0,-1,-3,0,0,9,3,0,0,-9,1,-3,-5,-8,0,80,0,-2,1,-1,1,2,-1,9,1};
constexpr int8_t f11_0[]={-20,9,18,-9,8,8,15,15,-4,-6,-3,-19,-12,3,11,0,0,0,18,-18,0,0,12,10,0,0,-6,-26,0,0,42,61};
constexpr int8_t f11_1[]={-7,4,0,0,2,2,0,0,3,-2,0,0,-6,2,0,0,-17,5,26,-20,10,22,18,16,-15,-5,-8,-27,-2,-6,10,10};
constexpr int8_t f13_0[]={-1,-26,-1,-16,-2,-16,-3,-7,0,0,0,0,2,-12,-3,-9};
constexpr int8_t f13_1[]={0,-14,-1,-10,0,-8,-1,-3,0,0,1,-6,0,0,-2,-4};
constexpr int8_t f13_2[]={0,-7,0,-3,0,-4,-1,-2};
constexpr int8_t f13_3[]={0,-1};
constexpr int8_t f13_4[]={4,-4,2,2,0,-5,0,15,0,0,0,0,0,-3,-6,4};
constexpr int8_t f13_5[]={1,-2,1,1,0,-2,-3,2};
constexpr int8_t f13_6[]={0,-1,-1,1};
constexpr int8_t f15_0[]={0,-5,15,-4,0,0,-21,-5,0,0,0,0,0,0,-22,-11,4,1,-12,19,0,0,-6,5,0,0,0,0,0,0,59,49};
constexpr int8_t f15_1[]={-10,-2,-9,28,-7,-1,-14,-8,18,13,16,8,0,54,-17,21,-1,-3,-11,-8,-7,35,-30,-11,-1,-1,-5,10,-16,19,-3,-1};
constexpr int8_t f15_2[]={0,-47,2,16,0,0,0,0,0,-40,-2,-5,36,10,2,6,0,-24,-2,3,0,0,0,0,20,-18,5,-1,9,-11,-3,1};
constexpr int8_t f15_3[]={-58,33,0,0,31,3,0,0,3,-2,15,-11,5,-1,-4,7,0,0,0,0,0,0,0,0,6,2,-28,-22,35,-5,-22,3};
constexpr int8_t f17_0[]={-6,0,0,0,-25,5,0,0,28,0,-12,0,-14,0,29,0,-3,-1,0,0,-12,-1,0,0,7,20,-25,91,30,10,12,72};
constexpr int8_t f17_1[]={-6,2,0,0,-14,-5,0,0,1,-2,4,9,-14,-5,-4,6,0,-3,0,0,0,3,0,0,0,3,0,6,0,-5,0,9};
constexpr int8_t f17_2[]={3,1,3,11,0,0,0,0,0,0,-17,4,0,0,1,0,1,-1,-4,0,0,0,0,0,0,0,-12,-5,0,0,-2,1};
constexpr int8_t f19_0[]={3,6,0,0,3,2,6,-5,0,-8,0,0,1,-8,12,-18,-13,-30,0,0,2,1,-6,-6,7,-3,0,0,4,2,15,-4};
constexpr int8_t f19_1[]={19,0,-40,-48,0,0,0,0,5,-18,1,-3,0,0,0,0,-11,-9,-15,8,-31,-35,-4,-9,4,-5,0,0,15,-12,5,28};
constexpr int8_t f19_2[]={8,12,10,-6,-6,-13,-15,-24,-4,-6,6,4,2,3,3,-8,0,0,0,0,0,0,0,0,3,1,-8,0,-1,-4,0,-1};
constexpr int8_t f19_3[]={-37,-1,0,0,1,0,-35,4,0,-5,0,0,0,1,0,-3,-68,-11,0,0,2,2,0,-17,0,12,0,0,0,-1,0,-1};
constexpr int8_t f19_4[]={0,20,0,0,9,3,-25,0,-40,-4,0,0,-4,-2,-13,-4,0,0,0,0,0,-2,0,0,0,1,0,0,0,2,0,4};
constexpr int8_t f19_5[]={5,-9,-5,-4,1,-1,2,-1,0,0,-1,-8,0,0,5,15,-1,-1,0,4,3,-3,-1,-2,0,0,2,-7,0,0,-4,3};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.inter && texture9[88]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[82]<=97))<<0) | (unsigned((texture9[94]<=4))<<1) | (unsigned((texture9[82]<=101))<<2) | (unsigned((raw<=224))<<3) | (unsigned((c<=6))<<4)];
    d+=f0_1[(unsigned((texture9[82]<=99))<<0) | (unsigned((texture9[94]<=4))<<1) | (unsigned((texture9[82]<=92))<<2) | (unsigned((texture9[76]<=10))<<3) | (unsigned((raw<=97))<<4)];
    d+=f0_2[(unsigned((texture9[82]<=104))<<0) | (unsigned((c<=1))<<1) | (unsigned((texture9[82]<=115))<<2) | (unsigned((texture9[96]<=0))<<3) | (unsigned((texture9[105]<=14))<<4)];
    d+=f0_3[(unsigned((texture9[82]<=106))<<0) | (unsigned((texture9[99]<=77))<<1) | (unsigned((texture9[105]<=9))<<2) | (unsigned((c<=1))<<3) | (unsigned((raw<=189))<<4)];
    d+=f0_4[(unsigned((texture9[76]<=10))<<0) | (unsigned((texture9[80]<=31))<<1) | (unsigned((raw<=391))<<2) | (unsigned((texture9[105]<=10))<<3) | (unsigned((texture9[91]<=19))<<4)];
    d+=f0_5[(unsigned((texture9[82]<=117))<<0) | (unsigned((c<=1))<<1) | (unsigned((raw<=350))<<2) | (unsigned((texture9[82]<=97))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_6[(unsigned((texture9[94]<=4))<<0) | (unsigned((texture9[82]<=115))<<1) | (unsigned((texture9[76]<=8))<<2) | (unsigned((texture9[82]<=90))<<3) | (unsigned((c<=7))<<4)];
    d+=f0_7[(unsigned((texture9[91]<=18))<<0) | (unsigned((texture9[105]<=14))<<1) | (unsigned((texture9[97]<=1))<<2) | (unsigned((texture9[82]<=99))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_8[(unsigned((texture9[82]<=106))<<0) | (unsigned((raw<=462))<<1) | (unsigned((texture9[99]<=77))<<2) | (unsigned((texture9[105]<=14))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_9[(unsigned((texture9[74]<=14))<<0) | (unsigned((texture9[97]<=1))<<1) | (unsigned((texture9[99]<=77))<<2) | (unsigned((texture9[82]<=92))<<3) | (unsigned((raw<=268))<<4)];
    d+=f0_10[(unsigned((texture9[96]<=0))<<0) | (unsigned((c<=7))<<1) | (unsigned((c<=6))<<2) | (unsigned((raw<=189))<<3) | (unsigned((texture9[82]<=101))<<4)];
    d+=f0_11[(unsigned((texture9[82]<=90))<<0) | (unsigned((raw<=112))<<1) | (unsigned((texture9[96]<=0))<<2) | (unsigned((texture9[76]<=10))<<3) | (unsigned((texture9[105]<=10))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[82]<=110))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[82]<=101))<<2) | (unsigned((raw<=332))<<3) | (unsigned((texture9[87]<=0))<<4)];
    d+=f1_1[(unsigned((texture9[80]<=35))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[100]<=0))<<2) | (unsigned((raw<=204))<<3) | (unsigned((texture9[89]<=1))<<4)];
    d+=f1_2[(unsigned((texture9[86]<=1))<<0) | (unsigned((c<=22))<<1) | (unsigned((texture9[100]<=1))<<2) | (unsigned((texture9[101]<=0))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_3[(unsigned((texture9[81]<=33))<<0) | (unsigned((c<=14))<<1) | (unsigned((texture9[77]<=13))<<2) | (unsigned((texture9[79]<=54))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_4[(unsigned((texture9[101]<=1))<<0) | (unsigned((c<=20))<<1) | (unsigned((texture9[80]<=36))<<2) | (unsigned((texture9[89]<=1))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_5[(unsigned((texture9[86]<=1))<<0) | (unsigned((c<=22))<<1) | (unsigned((texture9[87]<=0))<<2) | (unsigned((texture9[82]<=103))<<3) | (unsigned((texture9[100]<=1))<<4)];
    d+=f1_6[(unsigned((texture9[79]<=23))<<0) | (unsigned((texture9[87]<=0))<<1) | (unsigned((raw<=103))<<2) | (unsigned((texture9[81]<=35))<<3) | (unsigned((texture9[76]<=7))<<4)];
    d+=f1_7[(unsigned((texture9[105]<=16))<<0) | (unsigned((texture9[76]<=8))<<1) | (unsigned((c<=13))<<2) | (unsigned((texture9[80]<=34))<<3) | (unsigned((texture9[89]<=1))<<4)];
    d+=f1_8[(unsigned((texture9[80]<=35))<<0) | (unsigned((texture9[81]<=33))<<1) | (unsigned((texture9[89]<=1))<<2) | (unsigned((raw<=103))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_9[(unsigned((texture9[82]<=113))<<0) | (unsigned((c<=17))<<1) | (unsigned((texture9[105]<=12))<<2) | (unsigned((texture9[82]<=110))<<3) | (unsigned((raw<=220))<<4)];
    d+=f1_10[(unsigned((texture9[105]<=16))<<0) | (unsigned((texture9[76]<=7))<<1) | (unsigned((c<=15))<<2) | (unsigned((texture9[82]<=113))<<3) | (unsigned((raw<=103))<<4)];
    d+=f1_11[(unsigned((texture9[79]<=23))<<0) | (unsigned((texture9[87]<=0))<<1) | (unsigned((c<=22))<<2) | (unsigned((texture9[77]<=13))<<3) | (unsigned((c<=12))<<4)];
    return finish(raw,d);
  }
  case 2: {
    int d=0;
    d+=f2_0[(unsigned((texture9[94]<=4))<<0) | (unsigned((texture9[97]<=1))<<1) | (unsigned((texture9[82]<=87))<<2) | (unsigned((c<=26))<<3) | (unsigned((raw<=90))<<4)];
    d+=f2_1[(unsigned((texture9[94]<=4))<<0) | (unsigned((texture9[82]<=94))<<1) | (unsigned((texture9[99]<=45))<<2) | (unsigned((texture9[98]<=6))<<3) | (unsigned((raw<=401))<<4)];
    d+=f2_2[(unsigned((texture9[89]<=0))<<0) | (unsigned((texture9[82]<=93))<<1) | (unsigned((texture9[99]<=45))<<2) | (unsigned((raw<=298))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_3[(unsigned((texture9[99]<=68))<<0) | (unsigned((raw<=71))<<1) | (unsigned((texture9[82]<=85))<<2) | (unsigned((texture9[99]<=45))<<3) | (unsigned((raw<=401))<<4)];
    d+=f2_4[(unsigned((texture9[99]<=71))<<0) | (unsigned((raw<=453))<<1) | (unsigned((texture9[82]<=94))<<2) | (unsigned((texture9[99]<=45))<<3) | (unsigned((texture9[94]<=1))<<4)];
    d+=f2_5[(unsigned((texture9[89]<=0))<<0) | (unsigned((texture9[98]<=6))<<1) | (unsigned((texture9[82]<=85))<<2) | (unsigned((c<=26))<<3) | (unsigned((raw<=401))<<4)];
    d+=f2_6[(unsigned((texture9[75]<=30))<<0) | (unsigned((raw<=195))<<1) | (unsigned((texture9[82]<=87))<<2) | (unsigned((texture9[94]<=1))<<3) | (unsigned((texture9[89]<=0))<<4)];
    return finish(raw,d);
  }
  case 3: {
    int d=0;
    d+=f3_0[(unsigned((texture9[76]<=10))<<0) | (unsigned((c<=28))<<1) | (unsigned((texture9[105]<=13))<<2) | (unsigned((texture9[75]<=31))<<3) | (unsigned((raw<=413))<<4)];
    d+=f3_1[(unsigned((texture9[76]<=10))<<0) | (unsigned((texture9[81]<=30))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[105]<=12))<<3) | (unsigned((texture9[82]<=102))<<4)];
    d+=f3_2[(unsigned((texture9[76]<=10))<<0) | (unsigned((raw<=443))<<1) | (unsigned((texture9[81]<=34))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[105]<=12))<<4)];
    d+=f3_3[(unsigned((texture9[80]<=32))<<0) | (unsigned((raw<=462))<<1) | (unsigned((texture9[81]<=31))<<2) | (unsigned((texture9[76]<=10))<<3) | (unsigned((c<=28))<<4)];
    d+=f3_4[(unsigned((texture9[81]<=34))<<0) | (unsigned((c<=29))<<1) | (unsigned((texture9[82]<=104))<<2) | (unsigned((raw<=462))<<3) | (unsigned((texture9[105]<=13))<<4)];
    d+=f3_5[(unsigned((texture9[80]<=32))<<0) | (unsigned((raw<=376))<<1) | (unsigned((texture9[82]<=105))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[105]<=12))<<4)];
    d+=f3_6[(unsigned((texture9[81]<=34))<<0) | (unsigned((texture9[105]<=10))<<1) | (unsigned((c<=29))<<2) | (unsigned((raw<=376))<<3) | (unsigned((texture9[77]<=10))<<4)];
    d+=f3_7[(unsigned((texture9[81]<=31))<<0) | (unsigned((texture9[76]<=10))<<1) | (unsigned((raw<=268))<<2) | (unsigned((texture9[80]<=32))<<3) | (unsigned((c<=29))<<4)];
    return finish(raw,d);
  }
  case 4: {
    int d=0;
    d+=f4_0[(unsigned((texture9[91]<=25))<<0) | (unsigned((raw<=307))<<1) | (unsigned((c<=34))<<2) | (unsigned((texture9[81]<=31))<<3) | (unsigned((texture9[77]<=13))<<4)];
    d+=f4_1[(unsigned((texture9[91]<=25))<<0) | (unsigned((raw<=259))<<1) | (unsigned((texture9[77]<=13))<<2) | (unsigned((texture9[81]<=31))<<3) | (unsigned((raw<=111))<<4)];
    d+=f4_2[(unsigned((texture9[91]<=25))<<0) | (unsigned((raw<=206))<<1) | (unsigned((raw<=312))<<2) | (unsigned((raw<=439))<<3) | (unsigned((c<=34))<<4)];
    d+=f4_3[(unsigned((texture9[77]<=13))<<0) | (unsigned((texture9[81]<=31))<<1) | (unsigned((texture9[99]<=31))<<2) | (unsigned((raw<=111))<<3) | (unsigned((raw<=206))<<4)];
    d+=f4_4[(unsigned((texture9[82]<=91))<<0) | (unsigned((texture9[99]<=31))<<1) | (unsigned((raw<=439))<<2) | (unsigned((texture9[81]<=31))<<3) | (unsigned((c<=34))<<4)];
    return finish(raw,d);
  }
  case 5: {
    int d=0;
    d+=f5_0[(unsigned((texture9[99]<=61))<<0) | (unsigned((raw<=126))<<1) | (unsigned((texture9[84]<=2))<<2) | (unsigned((raw<=33))<<3) | (unsigned((c<=43))<<4)];
    d+=f5_1[(unsigned((texture9[99]<=60))<<0) | (unsigned((raw<=177))<<1) | (unsigned((c<=57))<<2) | (unsigned((c<=47))<<3) | (unsigned((texture9[99]<=31))<<4)];
    d+=f5_2[(unsigned((texture9[99]<=60))<<0) | (unsigned((texture9[84]<=2))<<1) | (unsigned((texture9[99]<=31))<<2) | (unsigned((c<=59))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_3[(unsigned((texture9[99]<=61))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=43))<<2) | (unsigned((raw<=3))<<3) | (unsigned((texture9[82]<=89))<<4)];
    d+=f5_4[(unsigned((texture9[99]<=31))<<0) | (unsigned((texture9[82]<=89))<<1) | (unsigned((c<=59))<<2) | (unsigned((c<=58))<<3) | (unsigned((raw<=19))<<4)];
    d+=f5_5[(unsigned((texture9[84]<=2))<<0) | (unsigned((c<=57))<<1) | (unsigned((texture9[99]<=31))<<2) | (unsigned((c<=55))<<3) | (unsigned((texture9[99]<=60))<<4)];
    return finish(raw,d);
  }
  case 6: {
    int d=0;
    d+=f6_0[(unsigned((texture9[93]<=0))<<0) | (unsigned((c<=71))<<1) | (unsigned((texture9[105]<=11))<<2) | (unsigned((raw<=33))<<3) | (unsigned((texture9[82]<=106))<<4)];
    d+=f6_1[(unsigned((texture9[105]<=13))<<0) | (unsigned((texture9[89]<=4))<<1) | (unsigned((c<=72))<<2) | (unsigned((raw<=10))<<3) | (unsigned((raw<=254))<<4)];
    d+=f6_2[(unsigned((texture9[105]<=13))<<0) | (unsigned((texture9[93]<=0))<<1) | (unsigned((c<=70))<<2) | (unsigned((texture9[105]<=11))<<3) | (unsigned((texture9[82]<=106))<<4)];
    d+=f6_3[(unsigned((texture9[105]<=13))<<0) | (unsigned((texture9[93]<=0))<<1) | (unsigned((c<=86))<<2) | (unsigned((texture9[93]<=2))<<3) | (unsigned((raw<=254))<<4)];
    d+=f6_4[(unsigned((texture9[105]<=13))<<0) | (unsigned((texture9[93]<=2))<<1) | (unsigned((texture9[105]<=11))<<2) | (unsigned((c<=86))<<3) | (unsigned((raw<=65))<<4)];
    d+=f6_5[(unsigned((texture9[82]<=106))<<0) | (unsigned((raw<=254))<<1) | (unsigned((c<=86))<<2) | (unsigned((texture9[105]<=12))<<3) | (unsigned((texture9[89]<=4))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f6_6[(unsigned((texture9[93]<=2))<<0) | (unsigned((raw<=254))<<1) | (unsigned((texture9[105]<=11))<<2) | (unsigned((c<=89))<<3) | (unsigned((raw<=33))<<4)];
    d+=f6_7[(unsigned((texture9[82]<=106))<<0) | (unsigned((raw<=278))<<1) | (unsigned((c<=86))<<2) | (unsigned((raw<=254))<<3) | (unsigned((texture9[89]<=4))<<4)];
    d+=f6_8[(unsigned((texture9[82]<=106))<<0) | (unsigned((raw<=65))<<1) | (unsigned((texture9[105]<=12))<<2) | (unsigned((texture9[97]<=1))<<3) | (unsigned((c<=86))<<4)];
    d+=f6_9[(unsigned((texture9[93]<=2))<<0) | (unsigned((c<=70))<<1) | (unsigned((texture9[89]<=4))<<2) | (unsigned((c<=79))<<3) | (unsigned((texture9[93]<=0))<<4)];
    return finish(raw,d);
  }
  case 7: {
    int d=0;
    d+=f7_0[(unsigned((texture9[91]<=29))<<0) | (unsigned((raw<=16))<<1) | (unsigned((c<=114))<<2) | (unsigned((texture9[82]<=104))<<3) | (unsigned((texture9[99]<=45))<<4)];
    d+=f7_1[(unsigned((texture9[99]<=45))<<0) | (unsigned((c<=134))<<1) | (unsigned((texture9[82]<=104))<<2) | (unsigned((raw<=92))<<3) | (unsigned((c<=128))<<4)];
    d+=f7_2[(unsigned((texture9[91]<=29))<<0) | (unsigned((c<=114))<<1) | (unsigned((c<=117))<<2) | (unsigned((raw<=223))<<3) | (unsigned((c<=128))<<4)];
    d+=f7_3[(unsigned((texture9[99]<=45))<<0) | (unsigned((c<=134))<<1) | (unsigned((raw<=223))<<2) | (unsigned((c<=128))<<3) | (unsigned((texture9[82]<=104))<<4)];
    return finish(raw,d);
  }
  case 8: {
    int d=0;
    d+=f8_0[(unsigned((texture9[95]<=1))<<0) | (unsigned((texture9[97]<=1))<<1) | (unsigned((raw<=132))<<2) | (unsigned((texture9[99]<=81))<<3) | (unsigned((raw<=337))<<4)];
    d+=f8_1[(unsigned((texture9[95]<=1))<<0) | (unsigned((texture9[97]<=1))<<1) | (unsigned((texture9[94]<=2))<<2) | (unsigned((texture9[99]<=46))<<3) | (unsigned((texture9[99]<=64))<<4)];
    d+=f8_2[(unsigned((texture9[95]<=1))<<0) | (unsigned((texture9[99]<=81))<<1) | (unsigned((raw<=132))<<2)];
    d+=f8_3[(unsigned((texture9[97]<=1))<<0)];
    d+=f8_4[(unsigned((texture9[94]<=2))<<0)];
    return finish(raw,d);
  }
  case 9: {
    int d=0;
    d+=f9_0[(unsigned((texture9[75]<=32))<<0) | (unsigned((raw<=1))<<1) | (unsigned((c<=169))<<2) | (unsigned((texture9[96]<=0))<<3) | (unsigned((raw<=419))<<4)];
    d+=f9_1[(unsigned((texture9[82]<=93))<<0) | (unsigned((raw<=3))<<1) | (unsigned((raw<=376))<<2) | (unsigned((raw<=310))<<3) | (unsigned((texture9[74]<=10))<<4)];
    d+=f9_2[(unsigned((texture9[105]<=9))<<0) | (unsigned((c<=171))<<1) | (unsigned((texture9[89]<=4))<<2) | (unsigned((raw<=96))<<3) | (unsigned((texture9[75]<=32))<<4)];
    d+=f9_3[(unsigned((texture9[105]<=9))<<0) | (unsigned((raw<=403))<<1) | (unsigned((raw<=447))<<2) | (unsigned((texture9[89]<=4))<<3) | (unsigned((texture9[75]<=32))<<4)];
    return finish(raw,d);
  }
  case 10: {
    int d=0;
    d+=f10_0[(unsigned((texture9[96]<=0))<<0) | (unsigned((texture9[84]<=1))<<1) | (unsigned((texture9[91]<=30))<<2) | (unsigned((texture9[97]<=1))<<3) | (unsigned((raw<=362))<<4)];
    d+=f10_1[(unsigned((texture9[96]<=0))<<0) | (unsigned((texture9[84]<=1))<<1) | (unsigned((texture9[105]<=14))<<2) | (unsigned((raw<=362))<<3) | (unsigned((texture9[82]<=100))<<4)];
    d+=f10_2[(unsigned((texture9[91]<=30))<<0) | (unsigned((c<=716))<<1) | (unsigned((texture9[96]<=0))<<2) | (unsigned((texture9[82]<=100))<<3) | (unsigned((raw<=178))<<4)];
    d+=f10_3[(unsigned((texture9[91]<=29))<<0) | (unsigned((c<=761))<<1) | (unsigned((raw<=281))<<2) | (unsigned((texture9[97]<=1))<<3) | (unsigned((texture9[84]<=1))<<4)];
    d+=f10_4[(unsigned((texture9[105]<=14))<<0) | (unsigned((raw<=407))<<1) | (unsigned((texture9[84]<=1))<<2) | (unsigned((texture9[91]<=30))<<3) | (unsigned((c<=716))<<4)];
    d+=f10_5[(unsigned((texture9[105]<=14))<<0) | (unsigned((raw<=178))<<1) | (unsigned((texture9[97]<=1))<<2) | (unsigned((c<=761))<<3) | (unsigned((raw<=362))<<4)];
    return finish(raw,d);
  }
  case 11: {
    int d=0;
    d+=f11_0[(unsigned((texture9[94]<=1))<<0) | (unsigned((raw<=9))<<1) | (unsigned((texture9[105]<=15))<<2) | (unsigned((texture9[100]<=1))<<3) | (unsigned((raw<=4))<<4)];
    d+=f11_1[(unsigned((texture9[94]<=1))<<0) | (unsigned((raw<=9))<<1) | (unsigned((texture9[105]<=15))<<2) | (unsigned((texture9[100]<=1))<<3) | (unsigned((raw<=48))<<4)];
    return finish(raw,d);
  }
  case 13: {
    int d=0;
    d+=f13_0[(unsigned((texture9[99]<=46))<<0) | (unsigned((texture9[105]<=10))<<1) | (unsigned((c<=590))<<2) | (unsigned((c<=556))<<3)];
    d+=f13_1[(unsigned((texture9[99]<=46))<<0) | (unsigned((c<=590))<<1) | (unsigned((texture9[105]<=10))<<2) | (unsigned((c<=556))<<3)];
    d+=f13_2[(unsigned((texture9[99]<=46))<<0) | (unsigned((c<=590))<<1) | (unsigned((texture9[105]<=10))<<2)];
    d+=f13_3[(unsigned((texture9[99]<=46))<<0)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((texture9[105]<=10))<<0) | (unsigned((texture9[99]<=46))<<1) | (unsigned((c<=590))<<2) | (unsigned((c<=556))<<3)];
    d+=f13_5[(unsigned((texture9[105]<=10))<<0) | (unsigned((texture9[99]<=46))<<1) | (unsigned((c<=590))<<2)];
    d+=f13_6[(unsigned((texture9[105]<=10))<<0) | (unsigned((texture9[99]<=46))<<1)];
    return finish(raw,d);
  }
  case 15: {
    int d=0;
    d+=f15_0[(unsigned((texture9[95]<=4))<<0) | (unsigned((c<=1244))<<1) | (unsigned((c<=1243))<<2) | (unsigned((raw<=2))<<3) | (unsigned((texture9[105]<=12))<<4)];
    d+=f15_1[(unsigned((texture9[95]<=4))<<0) | (unsigned((raw<=109))<<1) | (unsigned((c<=1238))<<2) | (unsigned((texture9[105]<=12))<<3) | (unsigned((texture9[104]<=36))<<4)];
    d+=f15_2[(unsigned((texture9[95]<=4))<<0) | (unsigned((raw<=423))<<1) | (unsigned((c<=1244))<<2) | (unsigned((c<=1251))<<3) | (unsigned((texture9[78]<=1))<<4)];
    d+=f15_3[(unsigned((texture9[104]<=36))<<0) | (unsigned((raw<=53))<<1) | (unsigned((texture9[105]<=12))<<2) | (unsigned((c<=1254))<<3) | (unsigned((c<=1238))<<4)];
    return finish(raw,d);
  }
  case 17: {
    int d=0;
    d+=f17_0[(unsigned((texture9[79]<=40))<<0) | (unsigned((raw<=15))<<1) | (unsigned((c<=1309))<<2) | (unsigned((raw<=34))<<3) | (unsigned((texture9[77]<=9))<<4)];
    d+=f17_1[(unsigned((texture9[77]<=9))<<0) | (unsigned((raw<=39))<<1) | (unsigned((c<=1309))<<2) | (unsigned((raw<=87))<<3) | (unsigned((texture9[77]<=7))<<4)];
    d+=f17_2[(unsigned((texture9[79]<=40))<<0) | (unsigned((raw<=195))<<1) | (unsigned((raw<=87))<<2) | (unsigned((raw<=141))<<3) | (unsigned((c<=1322))<<4)];
    return finish(raw,d);
  }
  case 19: {
    int d=0;
    d+=f19_0[(unsigned((texture9[95]<=4))<<0) | (unsigned((raw<=58))<<1) | (unsigned((raw<=217))<<2) | (unsigned((texture9[82]<=99))<<3) | (unsigned((c<=1291))<<4)];
    d+=f19_1[(unsigned((texture9[95]<=4))<<0) | (unsigned((c<=1343))<<1) | (unsigned((raw<=26))<<2) | (unsigned((texture9[80]<=36))<<3) | (unsigned((raw<=217))<<4)];
    d+=f19_2[(unsigned((texture9[95]<=3))<<0) | (unsigned((raw<=58))<<1) | (unsigned((texture9[80]<=32))<<2) | (unsigned((c<=1344))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_3[(unsigned((texture9[80]<=36))<<0) | (unsigned((raw<=60))<<1) | (unsigned((raw<=358))<<2) | (unsigned((texture9[80]<=32))<<3) | (unsigned((c<=1259))<<4)];
    d+=f19_4[(unsigned((texture9[80]<=36))<<0) | (unsigned((raw<=60))<<1) | (unsigned((raw<=358))<<2) | (unsigned((c<=1291))<<3) | (unsigned((texture9[82]<=99))<<4)];
    d+=f19_5[(unsigned((texture9[95]<=3))<<0) | (unsigned((c<=1343))<<1) | (unsigned((raw<=164))<<2) | (unsigned((c<=1259))<<3) | (unsigned((texture9[82]<=99))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 6 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=6;
const unsigned identity=0xCF06u;
const char revision[]="E10-M1-ST1 id=06 module=M scope=-1 run=M";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={49,0,29,0,96,0,83,0,32,16,12,-2,41,13,12,-1,0,0,0,0,0,0,0,0,-12,3,13,-19,83,-3,49,-6};
constexpr int8_t f0_1[]={20,9,34,20,6,-9,24,12,0,0,20,3,0,0,11,-11,0,-2,0,9,0,-17,0,-14,0,0,0,2,0,0,0,-1};
constexpr int8_t f0_2[]={17,-28,9,-17,0,-26,8,-1,18,-3,16,-8,16,-3,6,-4,1,-29,8,-7,-5,-22,-16,1,5,-20,10,-6,7,-17,4,1};
constexpr int8_t f0_3[]={-2,-1,18,-2,13,7,51,12,0,0,0,0,3,0,18,0,0,-9,0,-4,0,30,0,2,0,0,0,0,0,-2,0,-1};
constexpr int8_t f0_4[]={-1,0,39,41,-3,18,7,-3,0,-2,-23,-4,10,46,2,-1,-26,-23,0,0,-6,9,41,9,-18,-4,-27,-5,21,-11,2,0};
constexpr int8_t f0_5[]={-13,17,16,13,0,2,2,-1,0,-20,0,-8,0,8,0,2,-18,3,-24,13,11,14,-2,9,0,-13,0,3,0,27,0,0};
constexpr int8_t f0_6[]={9,-5,-3,1,14,-11,1,-16,0,14,0,-1,0,18,0,0,5,1,-11,-5,-5,-12,11,4,0,-2,0,1,0,1,0,0};
constexpr int8_t f0_7[]={-1,14,2,-1,-11,20,4,-11,-2,34,7,-2,4,-23,11,6,-3,18,11,-4,-1,-5,5,3,-3,7,-31,3,-2,12,-2,-1};
constexpr int8_t f0_8[]={0,0,10,0,-3,0,29,0,2,-1,-14,1,-9,1,-4,-1,3,0,31,0,4,0,26,0,4,0,-20,-5,14,0,16,-1};
constexpr int8_t f1_0[]={-7,-1,28,-13,0,3,0,-46,11,0,45,16,0,5,0,-18,0,0,0,0,0,2,0,-4,0,0,0,0,0,0,0,-9};
constexpr int8_t f1_1[]={-1,0,25,24,-3,0,26,-23,-4,7,53,20,-9,0,34,-1,0,6,0,0,0,2,0,-5,0,-25,0,0,0,-7,0,-15};
constexpr int8_t f1_2[]={1,-4,0,0,-2,0,0,0,-10,10,15,9,-1,8,13,-3,0,1,0,0,0,1,0,0,0,-2,0,15,0,-9,0,-10};
constexpr int8_t f1_3[]={2,14,28,11,-9,-1,-15,12,-1,-5,-2,-8,-9,-5,10,4,0,16,0,20,0,-3,0,-1,0,-3,0,2,0,0,0,0};
constexpr int8_t f1_4[]={1,10,1,-12,0,-10,0,13,-6,7,-3,-32,0,0,0,0,-2,12,2,5,0,-1,0,0,-3,-69,0,-9,0,16,0,2};
constexpr int8_t f1_5[]={-9,0,8,3,8,26,0,0,5,0,-1,-2,-2,-5,20,1,-2,3,13,0,-44,9,4,-4,-23,0,3,-2,-21,3,3,0};
constexpr int8_t f1_6[]={3,-1,-7,-3,-6,9,-8,18,1,-1,-4,-4,4,10,3,-5,-2,1,10,-1,6,-19,-1,1,0,1,0,-7,-16,-5,4,0};
constexpr int8_t f2_0[]={-17,-68,8,-5,-12,-37,13,-28,0,0,33,0,0,0,65,0,-11,-83,12,-52,1,-29,19,-20,0,0,25,-10,0,0,30,-12};
constexpr int8_t f2_1[]={-11,-23,-12,-4,-2,-12,12,-28,-7,-15,6,-7,1,-17,12,-1,0,0,-19,0,0,0,43,0,0,0,10,-11,0,0,14,-6};
constexpr int8_t f2_2[]={11,-47,6,0,-4,-4,24,0,11,13,17,8,64,-8,59,20,-2,-7,17,-19,-14,-27,-27,-2,-1,-9,5,-2,12,13,14,-4};
constexpr int8_t f2_3[]={-1,6,-19,-64,0,0,0,0,0,15,0,5,0,0,0,0,0,4,-7,-3,-5,-2,3,4,0,20,0,-2,0,4,0,-2};
constexpr int8_t f2_4[]={12,3,-7,-3,2,5,-12,2,1,14,-14,0,10,-2,-1,-3,18,-19,13,4,17,16,-41,25,11,7,-3,-1,3,1,0,1};
constexpr int8_t f2_5[]={9,2,0,0,-1,-1,0,0,26,18,0,0,-4,0,0,0,-8,-5,-16,-4,7,1,18,2,-9,0,10,3,-15,0,46,-2};
constexpr int8_t f2_6[]={-2,2,-4,-11,-4,-3,-3,8,2,2,-13,-29,-2,1,4,0,-6,3,-8,0,-6,-4,2,-1,8,28,-12,-53,-3,2,-1,0};
constexpr int8_t f2_7[]={24,3,-1,0,-7,3,3,2,2,0,-44,0,2,-2,8,0,16,-9,-12,-1,-14,7,-19,-9,3,4,-6,0,7,-4,6,0};
constexpr int8_t f3_0[]={-60,4,-18,-27,0,0,0,0,-31,16,-14,2,-20,2,-6,0,-25,4,-3,-6,0,0,0,0,-9,23,8,13,-13,-2,14,8};
constexpr int8_t f3_1[]={9,-35,-15,-33,0,-29,12,-2,5,-10,-4,-16,0,-17,11,-6,1,-18,-8,-4,0,16,16,-1,6,6,3,11,0,-29,-2,1};
constexpr int8_t f3_2[]={20,-3,2,-12,4,5,-24,-3,23,-24,3,-35,8,8,-14,11,-25,-6,8,8,-7,6,-4,-3,-18,-13,-38,-3,-1,0,5,0};
constexpr int8_t f3_3[]={-6,-2,-14,-7,23,5,-29,-41,-11,-7,-20,-29,-21,-13,-24,5,-5,3,-3,-5,9,10,0,-8,-2,3,-3,-2,3,-11,-3,-1};
constexpr int8_t f3_4[]={4,3,-7,2,0,21,0,1,-4,-9,1,-3,52,14,-63,7,0,-1,0,2,0,-15,0,-1,0,13,0,3,0,-2,0,2};
constexpr int8_t f3_5[]={-13,10,-4,12,-3,-9,-2,-8,0,0,0,0,2,1,-4,2,-3,-12,-14,-21,-9,-7,6,6,0,0,0,0,8,-3,-2,0};
constexpr int8_t f3_6[]={-7,-8,6,1,-3,1,1,-3,-3,0,4,0,8,-1,5,2,-6,-22,-33,7,28,37,9,-3,15,1,8,1,-2,-41,36,-1};
constexpr int8_t f3_7[]={0,3,-1,-5,-3,-2,12,0,0,0,-11,5,-3,3,0,3,-6,-1,17,-9,-14,0,6,6,-4,-1,-11,22,9,0,-9,-3};
constexpr int8_t f4_0[]={4,6,31,18,0,-3,10,-10,0,0,55,40,0,0,57,-19,4,0,15,17,3,-4,12,-4,0,0,30,23,0,0,26,-22};
constexpr int8_t f4_1[]={5,-8,0,0,0,0,0,0,5,0,13,-18,0,0,0,0,-6,-8,5,-7,0,0,10,-15,-1,-1,6,-1,0,0,13,-15};
constexpr int8_t f4_2[]={-1,-3,6,-1,-13,-24,3,2,0,0,-7,13,0,0,9,-28,4,-7,-3,-3,-29,-8,0,-1,0,0,2,3,0,0,6,-1};
constexpr int8_t f4_3[]={-2,1,26,3,0,0,0,0,-1,1,-3,13,0,3,-5,15,0,0,7,3,0,0,0,0,0,-1,8,39,-6,0,21,-12};
constexpr int8_t f5_0[]={-5,0,-23,-38,1,10,-44,13,8,17,-32,1,14,33,-28,-12,6,1,3,8,-7,27,-21,17,5,12,-19,4,8,50,-24,12};
constexpr int8_t f5_1[]={-2,-10,-3,-5,0,0,0,0,-6,-15,-17,18,9,96,-11,-1,1,5,-1,0,0,0,0,0,3,3,-14,6,14,60,-9,13};
constexpr int8_t f5_2[]={-1,0,-5,3,0,0,0,0,-19,-20,-21,-12,0,0,0,0,5,-3,23,-1,4,1,-15,1,0,0,0,0,-14,96,39,96};
constexpr int8_t f5_3[]={8,-23,-4,-3,3,11,-1,3,0,0,0,0,0,0,0,0,0,0,0,0,-15,-39,8,8,0,0,0,0,2,-11,0,-2};
constexpr int8_t f5_4[]={0,-1,-5,5,18,1,14,3,-2,0,-11,2,6,-2,9,33,-8,-9,-23,-13,19,-36,13,-1,4,0,-18,-1,-6,6,15,21};
constexpr int8_t f5_5[]={-8,5,8,-2,2,-5,15,-4,-11,4,26,-3,4,-2,-4,0,-47,-7,-13,0,7,17,-8,1,10,1,25,-2,13,-1,0,2};
constexpr int8_t f6_0[]={5,-7,-7,20,-9,15,-16,3,0,-27,8,9,-20,-15,-2,96,3,-1,-30,-6,-2,-1,-7,8,7,38,-34,32,-2,3,5,30};
constexpr int8_t f6_1[]={6,23,-16,-10,4,-30,-3,-6,-37,-72,-46,0,6,8,29,52,-9,-3,-19,1,3,-2,-15,10,-18,8,-3,-1,-2,-1,-1,7};
constexpr int8_t f6_2[]={1,0,-1,0,96,0,26,0,0,0,-6,0,42,0,-45,0,-22,12,18,-32,-5,-2,-6,-2,0,0,-3,3,-31,1,-19,-40};
constexpr int8_t f6_3[]={0,-1,0,-4,-1,-4,15,-35,-11,1,1,54,28,-24,29,-2,0,-1,-15,6,14,2,-12,17,3,0,-2,0,18,0,43,14};
constexpr int8_t f6_4[]={23,0,-1,0,-6,0,3,0,0,0,-1,0,0,0,-5,0,-10,1,-1,-2,-7,0,3,3,0,0,-4,5,0,0,5,-1};
constexpr int8_t f7_0[]={-4,11,-10,-1,0,0,0,0,-17,-37,8,4,0,0,0,0,-5,11,-25,3,-6,10,-33,3,-1,-8,-5,-3,11,-5,-25,-2};
constexpr int8_t f7_1[]={-3,-9,24,-5,10,20,-4,90,1,-3,43,-6,-21,2,26,15,0,0,0,0,27,23,9,-12,0,0,0,0,5,10,5,76};
constexpr int8_t f7_2[]={-3,1,1,1,-23,-11,-2,27,-4,8,-3,-1,-11,3,4,2,1,10,2,-3,-10,30,12,-1,12,5,-4,0,-9,5,-5,-1};
constexpr int8_t f7_3[]={0,-2,20,23,0,13,4,-3,0,25,0,-10,52,-33,0,0,-1,1,1,-16,-4,0,-14,24,3,2,10,60,11,4,17,7};
constexpr int8_t f8_0[]={-16,2,-11,14};
constexpr int8_t f8_1[]={-7,1};
constexpr int8_t f9_0[]={0,0,0,0,1,0,0,0,-16,0,96,0,0,0,0,0,0,-3,0,0,12,3,0,0,31,23,58,53,0,0,0,0};
constexpr int8_t f9_1[]={-83,0,0,0,-2,10,0,0,1,0,0,0,10,-3,0,0,0,0,0,0,0,0,0,0,1,0,74,0,0,-1,12,15};
constexpr int8_t f10_0[]={-56,-54,-15,-10,0,0,0,-7,-5,-4,-4,-2,0,0,-15,-7,-41,0,-15,-8,0,0,58,-1,-4,-1,9,-4,0,0,-4,-1};
constexpr int8_t f10_1[]={-22,-9,0,2,0,0,0,0,3,2,0,-3,-2,-3,0,1,-4,-1,0,-1,0,0,0,0,-3,0,0,-6,3,-3,0,0};
constexpr int8_t f10_2[]={-28,-13,0,0,0,0,0,0,-14,34,0,0,-6,-3,0,0,-12,-5,26,2,3,-1,-3,0,35,15,40,-20,0,2,-3,-4};
constexpr int8_t f10_3[]={-6,2,-1,0,0,0,0,0,56,6,-3,0,0,0,0,0,1,15,-1,-1,5,-33,0,1,-6,-39,3,-1,-10,13,-3,2};
constexpr int8_t f10_4[]={0,3,-40,-16,0,0,-6,-2,0,0,-12,18,0,0,25,5,-5,0,9,0,0,0,1,0,0,0,-3,-2,0,0,0,0};
constexpr int8_t f15_0[]={12,3,0,0,-14,1,0,0,0,0,0,0,-8,0,31,96,22,-2,0,0,-1,6,0,0,0,0,0,0,-3,-4,-6,52};
constexpr int8_t f15_1[]={0,16,0,0,24,14,0,0,6,2,0,0,-6,0,20,13,0,-44,0,0,18,2,0,0,11,0,0,0,-2,-1,-14,14};
constexpr int8_t f19_0[]={-23,16,0,0,0,0,0,0,-9,-11,0,0,1,-6,0,0,1,-2,-11,-25,0,0,0,0,11,-5,47,-11,4,0,16,14};
constexpr int8_t f19_1[]={-4,-6,1,10,11,38,-8,6,0,-1,-3,1,-22,4,-9,-6,6,1,-25,11,79,57,0,22,-3,10,-7,1,-10,-9,27,-10};
constexpr int8_t f19_2[]={1,-23,-20,55,-4,0,17,0,-23,8,41,26,-5,-1,-1,5,0,0,-12,0,0,0,1,4,0,0,13,-8,0,0,-1,0};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.inter && texture9[12] && a.channel==0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[73]<=16))<<0) | (unsigned((texture9[66]<=0))<<1) | (unsigned((c<=1))<<2) | (unsigned((texture9[73]<=19))<<3) | (unsigned((texture9[72]<=2))<<4)];
    d+=f0_1[(unsigned((texture9[73]<=17))<<0) | (unsigned((c<=6))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((c<=5))<<3) | (unsigned((texture9[73]<=14))<<4)];
    d+=f0_2[(unsigned((texture9[72]<=2))<<0) | (unsigned((texture9[73]<=14))<<1) | (unsigned((c<=5))<<2) | (unsigned((raw<=224))<<3) | (unsigned((texture9[67]<=0))<<4)];
    d+=f0_3[(unsigned((texture9[73]<=19))<<0) | (unsigned((c<=1))<<1) | (unsigned((texture9[67]<=2))<<2) | (unsigned((texture9[67]<=0))<<3) | (unsigned((texture9[72]<=2))<<4)];
    d+=f0_4[(unsigned((texture9[66]<=0))<<0) | (unsigned((texture9[68]<=8))<<1) | (unsigned((texture9[69]<=10))<<2) | (unsigned((texture9[73]<=16))<<3) | (unsigned((c<=1))<<4)];
    d+=f0_5[(unsigned((texture9[67]<=2))<<0) | (unsigned((raw<=439))<<1) | (unsigned((c<=7))<<2) | (unsigned((texture9[67]<=0))<<3) | (unsigned((texture9[66]<=0))<<4)];
    d+=f0_6[(unsigned((texture9[73]<=19))<<0) | (unsigned((c<=5))<<1) | (unsigned((raw<=159))<<2) | (unsigned((texture9[73]<=14))<<3) | (unsigned((texture9[68]<=8))<<4)];
    d+=f0_7[(unsigned((texture9[69]<=10))<<0) | (unsigned((texture9[68]<=8))<<1) | (unsigned((raw<=268))<<2) | (unsigned((texture9[72]<=2))<<3) | (unsigned((c<=6))<<4)];
    d+=f0_8[(unsigned((texture9[73]<=14))<<0) | (unsigned((texture9[72]<=2))<<1) | (unsigned((c<=1))<<2) | (unsigned((texture9[73]<=16))<<3) | (unsigned((raw<=112))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[73]<=19))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[73]<=16))<<2) | (unsigned((raw<=220))<<3) | (unsigned((texture9[73]<=9))<<4)];
    d+=f1_1[(unsigned((texture9[73]<=21))<<0) | (unsigned((c<=12))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((raw<=131))<<3) | (unsigned((texture9[73]<=10))<<4)];
    d+=f1_2[(unsigned((texture9[73]<=21))<<0) | (unsigned((c<=12))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[73]<=16))<<4)];
    d+=f1_3[(unsigned((texture9[73]<=19))<<0) | (unsigned((raw<=332))<<1) | (unsigned((texture9[68]<=8))<<2) | (unsigned((c<=22))<<3) | (unsigned((texture9[73]<=16))<<4)];
    d+=f1_4[(unsigned((texture9[73]<=10))<<0) | (unsigned((raw<=332))<<1) | (unsigned((texture9[73]<=9))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[67]<=1))<<4)];
    d+=f1_5[(unsigned((texture9[73]<=21))<<0) | (unsigned((c<=19))<<1) | (unsigned((raw<=332))<<2) | (unsigned((texture9[68]<=8))<<3) | (unsigned((texture9[66]<=0))<<4)];
    d+=f1_6[(unsigned((texture9[73]<=16))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=131))<<2) | (unsigned((texture9[66]<=0))<<3) | (unsigned((texture9[67]<=1))<<4)];
    return finish(raw,d);
  }
  case 2: {
    int d=0;
    d+=f2_0[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[68]<=5))<<1) | (unsigned((c<=26))<<2) | (unsigned((texture9[69]<=1))<<3) | (unsigned((texture9[73]<=15))<<4)];
    d+=f2_1[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[68]<=3))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((texture9[73]<=15))<<3) | (unsigned((texture9[69]<=1))<<4)];
    d+=f2_2[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[68]<=3))<<1) | (unsigned((raw<=72))<<2) | (unsigned((texture9[73]<=15))<<3) | (unsigned((texture9[56]<=3))<<4)];
    d+=f2_3[(unsigned((texture9[68]<=5))<<0) | (unsigned((texture9[73]<=10))<<1) | (unsigned((raw<=298))<<2) | (unsigned((texture9[69]<=1))<<3) | (unsigned((raw<=453))<<4)];
    d+=f2_4[(unsigned((texture9[66]<=0))<<0) | (unsigned((texture9[67]<=3))<<1) | (unsigned((texture9[68]<=5))<<2) | (unsigned((raw<=401))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_5[(unsigned((texture9[56]<=3))<<0) | (unsigned((raw<=195))<<1) | (unsigned((texture9[73]<=13))<<2) | (unsigned((texture9[69]<=1))<<3) | (unsigned((raw<=298))<<4)];
    d+=f2_6[(unsigned((texture9[66]<=0))<<0) | (unsigned((texture9[73]<=10))<<1) | (unsigned((raw<=401))<<2) | (unsigned((c<=26))<<3) | (unsigned((texture9[68]<=3))<<4)];
    d+=f2_7[(unsigned((texture9[56]<=3))<<0) | (unsigned((texture9[67]<=3))<<1) | (unsigned((texture9[68]<=3))<<2) | (unsigned((texture9[73]<=13))<<3) | (unsigned((raw<=298))<<4)];
    return finish(raw,d);
  }
  case 3: {
    int d=0;
    d+=f3_0[(unsigned((texture9[66]<=0))<<0) | (unsigned((c<=28))<<1) | (unsigned((texture9[73]<=11))<<2) | (unsigned((texture9[73]<=14))<<3) | (unsigned((raw<=413))<<4)];
    d+=f3_1[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[58]<=64))<<1) | (unsigned((texture9[69]<=2))<<2) | (unsigned((raw<=387))<<3) | (unsigned((c<=28))<<4)];
    d+=f3_2[(unsigned((texture9[66]<=0))<<0) | (unsigned((texture9[73]<=9))<<1) | (unsigned((raw<=462))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[65]<=1))<<4)];
    d+=f3_3[(unsigned((texture9[67]<=1))<<0) | (unsigned((texture9[62]<=4))<<1) | (unsigned((texture9[69]<=2))<<2) | (unsigned((texture9[73]<=9))<<3) | (unsigned((raw<=443))<<4)];
    d+=f3_4[(unsigned((texture9[73]<=14))<<0) | (unsigned((c<=28))<<1) | (unsigned((texture9[69]<=2))<<2) | (unsigned((texture9[58]<=64))<<3) | (unsigned((texture9[73]<=11))<<4)];
    d+=f3_5[(unsigned((texture9[73]<=16))<<0) | (unsigned((raw<=413))<<1) | (unsigned((texture9[56]<=3))<<2) | (unsigned((texture9[56]<=2))<<3) | (unsigned((texture9[62]<=4))<<4)];
    d+=f3_6[(unsigned((texture9[65]<=1))<<0) | (unsigned((texture9[73]<=12))<<1) | (unsigned((raw<=354))<<2) | (unsigned((c<=29))<<3) | (unsigned((texture9[69]<=2))<<4)];
    d+=f3_7[(unsigned((texture9[67]<=1))<<0) | (unsigned((raw<=268))<<1) | (unsigned((texture9[58]<=64))<<2) | (unsigned((c<=28))<<3) | (unsigned((texture9[62]<=4))<<4)];
    return finish(raw,d);
  }
  case 4: {
    int d=0;
    d+=f4_0[(unsigned((texture9[68]<=3))<<0) | (unsigned((raw<=206))<<1) | (unsigned((texture9[70]<=0))<<2) | (unsigned((raw<=111))<<3) | (unsigned((texture9[67]<=0))<<4)];
    d+=f4_1[(unsigned((texture9[68]<=3))<<0) | (unsigned((raw<=259))<<1) | (unsigned((raw<=91))<<2) | (unsigned((texture9[65]<=2))<<3) | (unsigned((c<=34))<<4)];
    d+=f4_2[(unsigned((texture9[70]<=0))<<0) | (unsigned((raw<=439))<<1) | (unsigned((texture9[68]<=3))<<2) | (unsigned((raw<=312))<<3) | (unsigned((c<=34))<<4)];
    d+=f4_3[(unsigned((texture9[65]<=2))<<0) | (unsigned((raw<=111))<<1) | (unsigned((texture9[68]<=2))<<2) | (unsigned((texture9[68]<=3))<<3) | (unsigned((texture9[70]<=0))<<4)];
    return finish(raw,d);
  }
  case 5: {
    int d=0;
    d+=f5_0[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[68]<=3))<<1) | (unsigned((raw<=126))<<2) | (unsigned((c<=51))<<3) | (unsigned((texture9[73]<=12))<<4)];
    d+=f5_1[(unsigned((texture9[62]<=3))<<0) | (unsigned((texture9[52]<=4))<<1) | (unsigned((raw<=39))<<2) | (unsigned((raw<=177))<<3) | (unsigned((texture9[67]<=0))<<4)];
    d+=f5_2[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[53]<=1))<<1) | (unsigned((c<=43))<<2) | (unsigned((raw<=3))<<3) | (unsigned((c<=47))<<4)];
    d+=f5_3[(unsigned((texture9[68]<=3))<<0) | (unsigned((texture9[73]<=12))<<1) | (unsigned((c<=59))<<2) | (unsigned((c<=55))<<3) | (unsigned((c<=57))<<4)];
    d+=f5_4[(unsigned((texture9[67]<=0))<<0) | (unsigned((c<=43))<<1) | (unsigned((raw<=19))<<2) | (unsigned((texture9[73]<=12))<<3) | (unsigned((texture9[69]<=4))<<4)];
    d+=f5_5[(unsigned((texture9[69]<=11))<<0) | (unsigned((raw<=149))<<1) | (unsigned((c<=57))<<2) | (unsigned((texture9[67]<=0))<<3) | (unsigned((texture9[62]<=3))<<4)];
    return finish(raw,d);
  }
  case 6: {
    int d=0;
    d+=f6_0[(unsigned((texture9[62]<=3))<<0) | (unsigned((c<=71))<<1) | (unsigned((texture9[73]<=9))<<2) | (unsigned((raw<=65))<<3) | (unsigned((texture9[52]<=9))<<4)];
    d+=f6_1[(unsigned((texture9[73]<=7))<<0) | (unsigned((c<=79))<<1) | (unsigned((raw<=278))<<2) | (unsigned((texture9[62]<=3))<<3) | (unsigned((texture9[52]<=9))<<4)];
    d+=f6_2[(unsigned((texture9[73]<=6))<<0) | (unsigned((c<=76))<<1) | (unsigned((raw<=10))<<2) | (unsigned((texture9[52]<=9))<<3) | (unsigned((texture9[73]<=7))<<4)];
    d+=f6_3[(unsigned((texture9[73]<=9))<<0) | (unsigned((c<=70))<<1) | (unsigned((raw<=33))<<2) | (unsigned((texture9[62]<=3))<<3) | (unsigned((texture9[52]<=9))<<4)];
    d+=f6_4[(unsigned((texture9[73]<=6))<<0) | (unsigned((raw<=254))<<1) | (unsigned((c<=89))<<2) | (unsigned((raw<=65))<<3) | (unsigned((texture9[73]<=9))<<4)];
    return finish(raw,d);
  }
  case 7: {
    int d=0;
    d+=f7_0[(unsigned((texture9[62]<=4))<<0) | (unsigned((texture9[68]<=1))<<1) | (unsigned((raw<=92))<<2) | (unsigned((c<=128))<<3) | (unsigned((raw<=321))<<4)];
    d+=f7_1[(unsigned((texture9[68]<=3))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=117))<<2) | (unsigned((texture9[67]<=0))<<3) | (unsigned((c<=114))<<4)];
    d+=f7_2[(unsigned((texture9[62]<=4))<<0) | (unsigned((c<=148))<<1) | (unsigned((texture9[68]<=4))<<2) | (unsigned((texture9[70]<=0))<<3) | (unsigned((raw<=300))<<4)];
    d+=f7_3[(unsigned((texture9[62]<=4))<<0) | (unsigned((raw<=16))<<1) | (unsigned((texture9[68]<=2))<<2) | (unsigned((c<=114))<<3) | (unsigned((texture9[70]<=0))<<4)];
    return finish(raw,d);
  }
  case 8: {
    int d=0;
    d+=f8_0[(unsigned((texture9[67]<=3))<<0) | (unsigned((raw<=132))<<1)];
    d+=f8_1[(unsigned((texture9[67]<=3))<<0)];
    return finish(raw,d);
  }
  case 9: {
    int d=0;
    d+=f9_0[(unsigned((texture9[73]<=7))<<0) | (unsigned((raw<=1))<<1) | (unsigned((c<=169))<<2) | (unsigned((raw<=3))<<3) | (unsigned((texture9[70]<=5))<<4)];
    d+=f9_1[(unsigned((texture9[73]<=7))<<0) | (unsigned((raw<=1))<<1) | (unsigned((texture9[70]<=5))<<2) | (unsigned((raw<=491))<<3) | (unsigned((raw<=403))<<4)];
    return finish(raw,d);
  }
  case 10: {
    int d=0;
    d+=f10_0[(unsigned((texture9[71]<=4))<<0) | (unsigned((c<=761))<<1) | (unsigned((c<=716))<<2) | (unsigned((texture9[56]<=3))<<3) | (unsigned((raw<=362))<<4)];
    d+=f10_1[(unsigned((texture9[71]<=4))<<0) | (unsigned((texture9[73]<=8))<<1) | (unsigned((raw<=362))<<2) | (unsigned((raw<=407))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_2[(unsigned((texture9[71]<=4))<<0) | (unsigned((c<=716))<<1) | (unsigned((texture9[56]<=3))<<2) | (unsigned((raw<=178))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_3[(unsigned((texture9[73]<=8))<<0) | (unsigned((texture9[56]<=3))<<1) | (unsigned((raw<=281))<<2) | (unsigned((c<=716))<<3) | (unsigned((raw<=329))<<4)];
    d+=f10_4[(unsigned((texture9[71]<=4))<<0) | (unsigned((raw<=281))<<1) | (unsigned((c<=761))<<2) | (unsigned((raw<=178))<<3) | (unsigned((texture9[56]<=3))<<4)];
    return finish(raw,d);
  }
  case 15: {
    int d=0;
    d+=f15_0[(unsigned((texture9[69]<=10))<<0) | (unsigned((raw<=1))<<1) | (unsigned((c<=1245))<<2) | (unsigned((c<=1243))<<3) | (unsigned((texture9[52]<=5))<<4)];
    d+=f15_1[(unsigned((texture9[69]<=10))<<0) | (unsigned((raw<=5))<<1) | (unsigned((c<=1245))<<2) | (unsigned((raw<=423))<<3) | (unsigned((texture9[52]<=5))<<4)];
    return finish(raw,d);
  }
  case 19: {
    int d=0;
    d+=f19_0[(unsigned((texture9[69]<=9))<<0) | (unsigned((raw<=26))<<1) | (unsigned((c<=1343))<<2) | (unsigned((c<=1344))<<3) | (unsigned((raw<=217))<<4)];
    d+=f19_1[(unsigned((texture9[67]<=0))<<0) | (unsigned((texture9[69]<=10))<<1) | (unsigned((raw<=58))<<2) | (unsigned((texture9[53]<=8))<<3) | (unsigned((c<=1291))<<4)];
    d+=f19_2[(unsigned((texture9[67]<=0))<<0) | (unsigned((raw<=164))<<1) | (unsigned((c<=1344))<<2) | (unsigned((texture9[69]<=9))<<3) | (unsigned((raw<=156))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 7 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=7;
const unsigned identity=0xCF07u;
const char revision[]="E10-M1-ST1 id=07 module=X scope=-1 run=X";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={25,-33,-17,-49,38,-1,-2,-17,-41,-31,-25,-86,-6,-19,-16,-45,13,-16,-19,-38,18,-8,1,-19,-24,-21,-20,-46,-22,-20,-15,-39};
constexpr int8_t f0_1[]={15,-2,4,-16,-15,-16,8,-26,25,9,14,-10,-8,-12,-21,-29,17,-2,11,-18,0,-7,2,-27,54,21,96,24,0,-2,26,-27};
constexpr int8_t f0_2[]={0,-65,0,0,9,-6,0,-19,-20,-31,0,0,5,-12,-14,-14,15,-32,0,0,22,1,43,45,-8,-23,0,0,18,-9,6,-7};
constexpr int8_t f0_3[]={10,-7,-4,-5,-5,-11,-4,-2,16,7,3,-7,7,-4,2,2,0,12,-16,-13,25,-13,-9,-8,-5,20,-23,-20,6,-16,-21,-14};
constexpr int8_t f0_4[]={1,-8,13,-9,8,-6,5,15,-3,-15,-15,-12,7,-4,29,-11,1,-3,6,-20,7,0,19,7,-8,-8,-7,-13,-3,-4,21,3};
constexpr int8_t f0_5[]={-8,1,7,-1,0,0,-2,-1,5,17,13,-21,0,0,4,-11,0,-15,11,-4,0,0,5,-11,-6,-17,-2,-3,0,0,0,1};
constexpr int8_t f0_6[]={1,-1,-2,2,-2,-7,-2,-9,8,8,30,-3,-4,-1,-20,-15,1,-1,-16,-3,2,-15,19,11,9,3,-5,3,-1,-6,-9,6};
constexpr int8_t f0_7[]={1,-10,-2,8,0,0,-4,6,5,-20,-4,60,0,-1,-4,-1,9,-2,-3,-8,-15,-1,-30,16,5,-1,4,4,-14,1,-4,-5};
constexpr int8_t f0_8[]={0,2,-7,0,-7,11,-22,-4,2,4,15,9,-5,58,-3,11,0,7,0,4,-12,-2,0,0,0,9,0,-18,-10,-12,-2,-9};
constexpr int8_t f0_9[]={-1,2,0,0,10,1,1,-7,-5,-13,0,0,3,-9,-1,0,1,2,0,0,-4,-6,-22,1,1,-3,0,0,-2,1,1,0};
constexpr int8_t f1_0[]={-1,-3,12,-32,9,3,0,-59,4,3,20,-3,28,3,11,-26,0,0,25,-27,0,0,7,-77,0,0,49,15,0,0,35,-23};
constexpr int8_t f1_1[]={1,-1,9,-12,13,4,0,-29,-15,0,7,3,-7,-5,18,-22,0,0,16,-7,0,0,12,-32,0,0,32,29,0,0,34,0};
constexpr int8_t f1_2[]={0,0,7,-24,0,0,0,0,0,0,6,-14,0,0,0,0,0,3,0,-10,-18,-13,8,0,0,0,16,-7,0,0,37,17};
constexpr int8_t f1_3[]={-13,15,1,1,0,0,0,0,20,-11,9,-3,0,0,0,0,0,0,2,-6,-18,15,4,4,7,1,52,-10,51,-34,-8,-7};
constexpr int8_t f2_0[]={-48,0,-13,0,-44,0,-9,0,-29,0,-19,0,-24,0,-1,0,-41,-26,-13,-1,-37,-19,6,30,-12,5,-1,19,-3,19,17,45};
constexpr int8_t f2_1[]={-2,40,7,0,9,23,0,6,5,0,0,0,36,11,0,-6,-15,10,0,4,-2,15,18,41,-15,-11,-3,0,11,48,-3,26};
constexpr int8_t f2_2[]={-5,0,-4,2,-3,0,2,26,-11,0,7,24,-6,0,12,39,-14,0,-6,7,-6,0,4,14,-16,0,15,48,-4,0,8,13};
constexpr int8_t f2_3[]={-4,11,3,-28,-8,2,-1,33,-2,11,-6,6,2,47,-1,16,-19,7,7,3,-27,2,-3,9,2,21,4,4,-1,40,2,7};
constexpr int8_t f2_4[]={6,12,-3,1,43,-6,-6,-9,-26,-10,-3,1,-2,17,38,3,3,23,-1,11,16,-16,-8,1,-41,34,23,-3,0,14,8,6};
constexpr int8_t f2_5[]={-2,0,7,0,0,0,0,0,4,0,30,0,0,0,-2,0,4,-8,35,-3,0,0,0,0,-3,11,21,-6,-3,-2,3,0};
constexpr int8_t f2_6[]={16,8,-5,-1,5,2,4,1,21,8,-7,14,-10,-11,-5,5,3,2,1,-1,-4,-2,-5,1,23,1,4,22,2,-1,-5,1};
constexpr int8_t f2_7[]={4,3,-1,-5,2,-14,-2,-6,-20,-21,-5,2,2,-3,5,-1,5,-14,2,11,-26,4,-5,6,-13,-26,5,-2,-9,2,13,1};
constexpr int8_t f2_8[]={4,-1,2,1,51,-2,-17,8,-17,2,1,-4,-14,25,11,8,39,3,-1,-2,-10,12,-10,7,22,-5,-4,1,0,0,27,0};
constexpr int8_t f2_9[]={-1,0,0,0,6,0,1,8,8,1,0,0,0,-12,0,10,0,-4,0,0,-14,6,4,-1,11,21,0,0,5,-6,4,-3};
constexpr int8_t f2_10[]={0,0,13,5,-1,-3,-28,5,-3,5,29,4,-2,6,27,17,1,1,-5,-3,0,3,25,0,-12,1,2,6,2,5,30,-3};
constexpr int8_t f2_11[]={4,0,7,-3,-3,0,11,4,-2,1,4,-2,7,1,-18,-2,30,-11,23,5,-8,-1,-5,4,9,-2,3,-11,-3,1,-3,-1};
constexpr int8_t f3_0[]={-39,0,-20,0,-46,0,-3,0,-32,-12,-18,-10,-16,-1,2,8,-33,0,-11,0,-18,0,1,0,-4,15,5,23,-14,4,6,12};
constexpr int8_t f3_1[]={0,0,-1,0,-10,0,2,0,-19,0,-2,0,-3,0,8,0,1,19,-4,14,-3,13,8,6,0,13,3,14,-1,12,2,-3};
constexpr int8_t f3_2[]={25,0,0,0,0,0,0,0,-18,11,-2,11,0,0,0,0,-6,0,-5,0,-13,0,0,0,-16,3,8,22,-8,-11,4,-1};
constexpr int8_t f3_3[]={9,-9,-31,6,-11,19,0,17,-13,2,3,-2,-9,-25,-10,-6,5,-8,15,9,-57,2,0,-7,-3,1,-16,3,-4,-1,11,4};
constexpr int8_t f3_4[]={3,-6,-1,5,-4,19,3,12,-8,7,-1,-8,-5,-27,5,14,0,12,19,15,4,9,-6,-31,-3,6,1,9,-1,2,1,1};
constexpr int8_t f3_5[]={3,1,4,-27,0,-2,0,-18,-6,-17,16,-4,0,8,8,27,-3,9,15,-26,1,-1,-2,3,1,-43,13,0,-1,4,-5,-23};
constexpr int8_t f3_6[]={22,12,-14,-12,-5,0,-4,1,0,-7,0,0,-12,5,22,1,2,2,16,-3,-4,0,6,0,4,3,0,-37,-12,2,-2,-3};
constexpr int8_t f3_7[]={2,6,4,-2,-11,2,-2,-2,-3,0,-4,-1,-4,5,12,0,-1,12,4,-3,-4,2,-9,5,0,2,0,3,1,1,-4,-2};
constexpr int8_t f4_0[]={8,0,0,0,12,7,0,0,-7,4,0,0,4,3,0,0,7,-20,25,15,-2,-16,20,17,4,-17,15,-11,-6,-25,4,-32};
constexpr int8_t f4_1[]={1,0,10,0,-1,9,4,-12,0,0,47,0,0,0,47,10,-3,0,10,-9,-2,-4,-2,-16,0,0,29,0,0,0,18,-27};
constexpr int8_t f4_2[]={1,-9,4,-17,1,0,-4,11,0,0,21,0,0,0,-2,18,0,15,3,-9,-2,-3,-2,-11,0,0,8,26,0,0,10,-20};
constexpr int8_t f4_3[]={-3,2,0,0,-27,-52,0,0,2,16,-4,-24,-6,0,2,1,-4,-15,0,0,-2,3,0,0,0,5,41,-6,0,-2,4,-1};
constexpr int8_t f4_4[]={0,0,2,0,-7,-4,0,-3,-26,0,-7,0,0,0,0,0,0,0,12,0,-19,-1,-10,24,0,0,1,0,2,-2,51,-10};
constexpr int8_t f4_5[]={4,16,-24,0,-5,6,1,-35,0,-7,-5,0,2,11,1,9,2,6,38,13,-2,-3,1,2,-1,1,-29,19,0,0,1,-2};
constexpr int8_t f5_0[]={4,7,0,0,3,-15,0,0,18,7,0,0,-6,-38,0,0,-1,1,18,-2,2,2,4,-39,1,-4,31,3,3,-20,2,-27};
constexpr int8_t f5_1[]={-1,3,14,3,-8,-8,21,-32,5,0,16,35,-31,-16,-14,-10,6,-1,23,-22,1,-9,12,-33,9,-20,78,-24,1,-23,19,-9};
constexpr int8_t f5_2[]={-2,2,1,-2,4,4,3,1,0,10,1,-19,-2,-8,1,-9,0,0,-5,-17,0,0,43,5,0,0,-4,-27,0,0,96,18};
constexpr int8_t f5_3[]={1,12,1,-7,1,1,12,-7,0,0,0,0,0,0,0,0,-4,-14,-8,-34,-1,-2,8,1,5,7,2,-8,-3,3,2,-3};
constexpr int8_t f5_4[]={0,-4,11,-1,0,0,0,0,-1,4,-16,-24,-1,-1,2,5,-2,-12,11,-17,0,0,0,0,2,5,27,-33,0,-10,19,14};
constexpr int8_t f5_5[]={0,-10,0,0,-3,4,2,-3,-13,-8,0,0,-12,4,-11,-9,2,-2,0,0,0,3,1,-2,63,0,0,0,-10,55,-5,6};
constexpr int8_t f6_0[]={0,-1,5,-19,11,-4,-35,-31,-2,4,38,10,96,-20,20,-18,6,-5,5,-4,0,4,1,-27,12,16,48,15,-36,34,-29,-36};
constexpr int8_t f6_1[]={6,-14,-6,-9,-2,2,9,-2,-13,-29,1,-12,4,0,2,-3,0,-9,0,-33,0,4,0,9,0,-6,0,-6,0,7,0,-27};
constexpr int8_t f6_2[]={0,8,-2,-22,0,0,0,0,2,23,11,1,-6,79,-46,-19,3,0,2,-5,0,0,0,0,-18,-5,6,-12,77,24,8,-41};
constexpr int8_t f6_3[]={6,-11,-6,-16,0,0,-1,-1,0,-11,-12,13,0,0,3,0,5,-8,-25,13,0,0,-1,4,9,-3,-14,0,0,0,1,-11};
constexpr int8_t f6_4[]={0,8,-6,30,6,-29,-1,-32,5,-4,-4,-3,-1,4,11,-19,1,11,2,-16,-8,-9,14,-4,-3,-5,3,7,-9,2,8,-12};
constexpr int8_t f6_5[]={11,60,-2,-3,1,-6,1,0,18,-21,1,-1,0,-5,-1,1,0,0,7,17,0,0,-6,6,0,0,8,-5,0,0,12,-8};
constexpr int8_t f7_0[]={1,0,24,0,1,0,2,0,1,0,21,0,1,0,17,0,-1,-3,62,-5,-8,-23,4,-39,-11,1,16,0,10,-2,53,62};
constexpr int8_t f7_1[]={3,6,-1,-22,-6,-17,6,38,-2,-5,-7,-10,-5,-2,17,11,3,1,8,19,-4,-27,-2,-16,-5,-9,10,-19,5,4,20,-13};
constexpr int8_t f7_2[]={-4,-14,4,-26,0,0,0,0,0,0,0,0,0,0,0,0,3,7,-1,-14,0,0,0,0,-7,11,2,-19,10,-36,12,-3};
constexpr int8_t f7_3[]={0,3,0,0,8,15,0,0,-1,-8,0,0,-2,-5,0,0,-1,-8,3,5,1,-18,-2,-22,6,1,-28,-4,6,-3,2,2};
constexpr int8_t f7_4[]={1,5,1,-16,0,0,-3,-8,-11,6,0,18,0,0,5,-1,-1,6,0,-9,0,0,-11,-8,1,13,1,-4,0,0,-2,-27};
constexpr int8_t f7_5[]={1,10,0,0,-1,48,0,0,1,-2,0,0,-5,3,0,0,-1,27,16,-22,0,-35,-5,-26,1,0,4,-13,0,0,8,-3};
constexpr int8_t f8_0[]={20,1,10,-27,3,-14,-19,-36,30,6,22,-19,19,1,-11,-22,0,-7,0,0,0,-37,0,-29,0,-13,0,-2,0,-16,0,-33};
constexpr int8_t f8_1[]={13,-1,7,-18,6,-3,-8,-13,17,24,30,-2,16,10,9,5,0,-8,0,-2,0,-9,0,-16,0,-3,0,0,0,-8,0,-11};
constexpr int8_t f8_2[]={5,-1,1,-9,0,0,0,0,5,1,6,-3,0,0,0,0,3,1,-12,-6,-2,-6,-4,-5,22,-2,4,-10,5,-1,-2,-8};
constexpr int8_t f8_3[]={1,-4,7,-4};
constexpr int8_t f9_0[]={5,-6,0,0,12,-14,96,-6,-9,8,0,0,39,-15,-6,41,3,-2,0,0,9,-10,87,-5,-6,-8,0,0,27,18,-2,-10};
constexpr int8_t f9_1[]={1,-5,0,0,17,-1,0,0,-8,-4,0,0,36,15,0,0,6,5,53,-20,0,0,0,0,45,5,66,75,0,0,0,0};
constexpr int8_t f9_2[]={-4,-9,6,-9,0,0,0,0,6,34,1,6,0,0,0,0,11,43,-6,-5,-2,96,-4,-19,-8,-40,0,8,6,12,0,-12};
constexpr int8_t f9_3[]={0,-9,0,0,-1,0,0,0,0,38,0,0,-14,6,0,0,1,6,9,-17,-6,10,28,6,-2,10,0,-11,13,-8,-2,16};
constexpr int8_t f9_4[]={-3,1,34,-8,0,48,-46,-11,4,0,8,1,-1,-5,25,-1,4,-6,25,-9,1,5,-4,-9,-3,-1,31,4,2,-22,1,1};
constexpr int8_t f10_0[]={17,-8,-1,15,1,-9,-6,6,-3,-26,-12,-22,-10,-19,-21,-25,12,0,4,-13,3,-35,-7,-35,4,-2,-6,-16,-2,-9,-12,-21};
constexpr int8_t f10_1[]={2,-7,12,-11,0,-2,1,-7,-5,-15,2,0,-3,0,-2,-11,0,0,-1,-1,0,0,3,-30,0,0,0,-12,0,0,-9,-9};
constexpr int8_t f10_2[]={1,1,10,-38,0,-1,-7,-6,-3,6,-31,-96,3,-3,-4,21,-11,-25,-27,-12,3,0,4,-3,16,1,8,-30,0,-5,-13,-15};
constexpr int8_t f10_3[]={1,0,-14,1,3,-1,0,-4,-9,-3,-14,-25,-3,1,16,-14,0,0,-1,0,7,0,-2,-5,13,-10,37,17,27,-11,-13,-2};
constexpr int8_t f10_4[]={2,3,-7,36,6,-6,0,15,4,-3,-7,-16,-17,-11,0,-5,-3,-22,-3,0,5,1,-1,-14,-10,5,-15,18,4,10,3,1};
constexpr int8_t f10_5[]={-12,4,2,-1,2,2,3,-1,0,0,-2,-5,0,0,6,0,-30,5,0,7,45,2,-12,-1,0,0,1,-3,0,0,13,1};
constexpr int8_t f10_6[]={1,0,-3,0,-6,0,7,-9,-3,0,22,2,5,0,0,0,0,0,-1,-5,-4,0,4,2,3,0,-13,0,11,0,1,-2};
constexpr int8_t f10_7[]={1,-17,-4,27,3,5,15,-20,4,-1,-12,4,-41,-7,18,4,1,0,-1,0,-2,5,-5,-14,0,-16,0,-4,1,-1,-1,42};
constexpr int8_t f10_8[]={10,10,0,0,-5,-15,0,0,0,-1,10,28,0,0,-32,0,-10,4,0,0,3,12,46,0,2,0,-20,-37,0,-1,10,-46};
constexpr int8_t f10_9[]={-11,-61,19,10,-2,-10,16,-17,3,12,-7,-27,1,-3,-3,13,0,0,4,35,0,0,-1,1,0,0,3,-14,0,0,0,0};
constexpr int8_t f10_10[]={-57,-5,-3,2,15,-45,-5,2,12,18,-18,0,0,0,6,-19,7,22,-6,-1,0,0,-20,-10,0,-19,0,1,0,22,-17,-2};
constexpr int8_t f10_11[]={-30,0,10,0,12,0,-63,0,-1,20,-4,0,27,0,-1,0,-7,42,2,-52,8,0,-4,-56,-2,18,1,0,0,18,-1,-29};
constexpr int8_t f11_0[]={1,-14,0,0,-6,-2,0,0,0,0,0,0,10,-5,39,-12};
constexpr int8_t f11_1[]={0,-5,10,-10};
constexpr int8_t f13_0[]={-2,-13,3,-1,0,0,0,0,-7,-3,11,-11,0,-11,0,-8,-6,-10,9,-7,0,0,0,0,19,-23,-29,-11,1,-8,3,-2};
constexpr int8_t f13_1[]={-1,-6,2,0,0,0,0,0,-3,-1,4,-5,0,-5,0,-4,-2,-5,4,-3,0,0,0,0,7,-14,-17,-6,0,-4,2,-1};
constexpr int8_t f13_2[]={0,-2,1,-1};
constexpr int8_t f13_3[]={0,0,-1,0};
constexpr int8_t f13_4[]={-2,0,0,0,-1,0,0,0,25,-10,0,0,-3,5,0,0,-4,-2,-1,5,4,9,-4,-2,19,17,1,14,-3,-9,-3,4};
constexpr int8_t f13_5[]={-1,0,0,0,0,0,0,0,11,-5,0,0,-1,3,0,0,-2,0,0,2,2,4,-2,0,8,10,1,6,-1,-4,-1,1};
constexpr int8_t f14_0[]={9,-10,14,3,0,0,3,-3,5,-4,24,9,0,0,5,2};
constexpr int8_t f14_1[]={4,-5,7,1,0,0,1,-1,2,-2,12,4,0,0,2,1};
constexpr int8_t f14_2[]={1,0};
constexpr int8_t f15_0[]={9,-1,0,0,0,0,0,0,-4,6,0,0,3,-6,96,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,-6,83};
constexpr int8_t f15_1[]={4,0,0,0,-8,3,0,0,-1,-3,26,-20,12,2,-14,-10,0,0,0,0,3,2,0,0,0,0,0,0,45,5,-2,-2};
constexpr int8_t f17_0[]={-4,-2,0,0,4,-10,0,0,5,-24,0,0,-7,-22,0,0,0,0,0,0,0,0,0,0,4,-3,24,25,-4,-17,36,2};
constexpr int8_t f17_1[]={-2,6,0,0,-16,1,0,0,13,-8,67,-20,-2,-1,-3,46,0,0,0,0,0,-4,0,0,0,0,0,0,1,-5,46,37};
constexpr int8_t f17_2[]={1,3,0,0,-9,-4,0,0,0,0,0,0,0,-1,0,0,6,-8,6,-37,1,0,9,49,0,0,0,0,0,-4,4,3};
constexpr int8_t f19_0[]={0,-2,8,-10,-4,1,2,-3,-6,-17,11,-21,0,5,25,-8,0,0,24,-8,0,0,25,11,0,0,11,-36,0,0,-18,-16};
constexpr int8_t f19_1[]={-1,2,7,-6,6,-1,8,-25,15,-50,-3,-17,17,-22,0,-1,0,0,0,0,0,0,0,0,2,-5,7,1,10,-7,-35,-5};
constexpr int8_t f19_2[]={-5,6,-2,5,0,-32,1,0,0,0,0,-6,0,0,4,5,20,-23,-2,3,-3,-23,4,-4,0,0,-13,-6,0,0,9,-1};
constexpr int8_t f19_3[]={21,4,4,-28,0,0,0,0,0,-21,0,-4,-10,-43,8,-9,0,0,-6,10,0,0,0,0,0,0,1,3,0,0,-5,7};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.inter && texture9[143]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[139]<=141))<<0) | (unsigned((texture9[131]<=162))<<1) | (unsigned((raw<=268))<<2) | (unsigned((texture9[141]<=134))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_1[(unsigned((texture9[139]<=149))<<0) | (unsigned((texture9[125]<=236))<<1) | (unsigned((texture9[141]<=134))<<2) | (unsigned((raw<=112))<<3) | (unsigned((texture9[124]<=283))<<4)];
    d+=f0_2[(unsigned((texture9[131]<=108))<<0) | (unsigned((c<=1))<<1) | (unsigned((c<=7))<<2) | (unsigned((texture9[139]<=149))<<3) | (unsigned((texture9[124]<=283))<<4)];
    d+=f0_3[(unsigned((texture9[131]<=52))<<0) | (unsigned((c<=5))<<1) | (unsigned((texture9[125]<=236))<<2) | (unsigned((raw<=205))<<3) | (unsigned((texture9[139]<=130))<<4)];
    d+=f0_4[(unsigned((texture9[139]<=140))<<0) | (unsigned((raw<=97))<<1) | (unsigned((texture9[124]<=283))<<2) | (unsigned((texture9[131]<=136))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f0_5[(unsigned((texture9[141]<=134))<<0) | (unsigned((c<=7))<<1) | (unsigned((c<=5))<<2) | (unsigned((texture9[136]<=30))<<3) | (unsigned((texture9[125]<=236))<<4)];
    d+=f0_6[(unsigned((texture9[139]<=149))<<0) | (unsigned((texture9[131]<=52))<<1) | (unsigned((c<=1))<<2) | (unsigned((raw<=149))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f0_7[(unsigned((texture9[125]<=340))<<0) | (unsigned((c<=1))<<1) | (unsigned((texture9[131]<=162))<<2) | (unsigned((raw<=189))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f0_8[(unsigned((texture9[124]<=283))<<0) | (unsigned((texture9[131]<=52))<<1) | (unsigned((texture9[141]<=134))<<2) | (unsigned((raw<=97))<<3) | (unsigned((texture9[139]<=130))<<4)];
    d+=f0_9[(unsigned((texture9[139]<=149))<<0) | (unsigned((raw<=268))<<1) | (unsigned((raw<=350))<<2) | (unsigned((c<=6))<<3) | (unsigned((texture9[131]<=103))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[139]<=158))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[141]<=146))<<2) | (unsigned((raw<=332))<<3) | (unsigned((c<=12))<<4)];
    d+=f1_1[(unsigned((texture9[139]<=158))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[138]<=141))<<2) | (unsigned((raw<=131))<<3) | (unsigned((c<=12))<<4)];
    d+=f1_2[(unsigned((texture9[139]<=152))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=81))<<2) | (unsigned((c<=12))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_3[(unsigned((texture9[139]<=152))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=103))<<2) | (unsigned((texture9[138]<=141))<<3) | (unsigned((raw<=412))<<4)];
    return finish(raw,d);
  }
  case 2: {
    int d=0;
    d+=f2_0[(unsigned((texture9[139]<=140))<<0) | (unsigned((texture9[123]<=652))<<1) | (unsigned((texture9[125]<=534))<<2) | (unsigned((c<=26))<<3) | (unsigned((texture9[139]<=146))<<4)];
    d+=f2_1[(unsigned((texture9[141]<=137))<<0) | (unsigned((texture9[131]<=3))<<1) | (unsigned((texture9[123]<=652))<<2) | (unsigned((raw<=90))<<3) | (unsigned((texture9[137]<=33))<<4)];
    d+=f2_2[(unsigned((texture9[139]<=134))<<0) | (unsigned((texture9[139]<=146))<<1) | (unsigned((texture9[125]<=292))<<2) | (unsigned((raw<=195))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f2_3[(unsigned((texture9[139]<=128))<<0) | (unsigned((raw<=401))<<1) | (unsigned((c<=26))<<2) | (unsigned((texture9[123]<=652))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f2_4[(unsigned((texture9[141]<=140))<<0) | (unsigned((texture9[137]<=33))<<1) | (unsigned((texture9[130]<=51))<<2) | (unsigned((texture9[139]<=134))<<3) | (unsigned((texture9[125]<=753))<<4)];
    d+=f2_5[(unsigned((texture9[131]<=3))<<0) | (unsigned((raw<=72))<<1) | (unsigned((texture9[136]<=26))<<2) | (unsigned((texture9[125]<=521))<<3) | (unsigned((texture9[131]<=37))<<4)];
    d+=f2_6[(unsigned((texture9[139]<=146))<<0) | (unsigned((texture9[136]<=32))<<1) | (unsigned((texture9[123]<=652))<<2) | (unsigned((raw<=195))<<3) | (unsigned((texture9[129]<=91))<<4)];
    d+=f2_7[(unsigned((texture9[125]<=292))<<0) | (unsigned((raw<=453))<<1) | (unsigned((texture9[130]<=51))<<2) | (unsigned((texture9[136]<=30))<<3) | (unsigned((texture9[141]<=140))<<4)];
    d+=f2_8[(unsigned((texture9[136]<=32))<<0) | (unsigned((texture9[123]<=652))<<1) | (unsigned((raw<=72))<<2) | (unsigned((texture9[139]<=137))<<3) | (unsigned((texture9[130]<=51))<<4)];
    d+=f2_9[(unsigned((texture9[137]<=33))<<0) | (unsigned((raw<=298))<<1) | (unsigned((raw<=328))<<2) | (unsigned((texture9[139]<=128))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_10[(unsigned((texture9[139]<=146))<<0) | (unsigned((texture9[141]<=140))<<1) | (unsigned((texture9[125]<=534))<<2) | (unsigned((raw<=195))<<3) | (unsigned((texture9[123]<=652))<<4)];
    d+=f2_11[(unsigned((texture9[137]<=33))<<0) | (unsigned((raw<=195))<<1) | (unsigned((texture9[139]<=143))<<2) | (unsigned((texture9[136]<=26))<<3) | (unsigned((texture9[131]<=37))<<4)];
    return finish(raw,d);
  }
  case 3: {
    int d=0;
    d+=f3_0[(unsigned((texture9[131]<=66))<<0) | (unsigned((raw<=443))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[131]<=149))<<3) | (unsigned((texture9[135]<=32))<<4)];
    d+=f3_1[(unsigned((texture9[131]<=38))<<0) | (unsigned((raw<=376))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[136]<=31))<<3) | (unsigned((texture9[131]<=149))<<4)];
    d+=f3_2[(unsigned((texture9[131]<=10))<<0) | (unsigned((raw<=462))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[131]<=86))<<3) | (unsigned((c<=29))<<4)];
    d+=f3_3[(unsigned((texture9[135]<=32))<<0) | (unsigned((texture9[131]<=105))<<1) | (unsigned((texture9[125]<=156))<<2) | (unsigned((texture9[141]<=158))<<3) | (unsigned((raw<=462))<<4)];
    d+=f3_4[(unsigned((texture9[131]<=10))<<0) | (unsigned((raw<=413))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[136]<=31))<<3) | (unsigned((texture9[125]<=156))<<4)];
    d+=f3_5[(unsigned((texture9[131]<=38))<<0) | (unsigned((raw<=268))<<1) | (unsigned((texture9[141]<=158))<<2) | (unsigned((c<=29))<<3) | (unsigned((texture9[125]<=156))<<4)];
    d+=f3_6[(unsigned((texture9[135]<=32))<<0) | (unsigned((raw<=354))<<1) | (unsigned((texture9[137]<=33))<<2) | (unsigned((texture9[131]<=38))<<3) | (unsigned((texture9[136]<=31))<<4)];
    d+=f3_7[(unsigned((texture9[125]<=784))<<0) | (unsigned((texture9[136]<=31))<<1) | (unsigned((texture9[131]<=105))<<2) | (unsigned((c<=28))<<3) | (unsigned((raw<=392))<<4)];
    return finish(raw,d);
  }
  case 4: {
    int d=0;
    d+=f4_0[(unsigned((texture9[139]<=126))<<0) | (unsigned((raw<=206))<<1) | (unsigned((texture9[127]<=56))<<2) | (unsigned((texture9[125]<=277))<<3) | (unsigned((c<=34))<<4)];
    d+=f4_1[(unsigned((texture9[139]<=125))<<0) | (unsigned((raw<=283))<<1) | (unsigned((texture9[131]<=194))<<2) | (unsigned((raw<=111))<<3) | (unsigned((texture9[125]<=420))<<4)];
    d+=f4_2[(unsigned((texture9[139]<=125))<<0) | (unsigned((raw<=238))<<1) | (unsigned((texture9[131]<=32))<<2) | (unsigned((raw<=91))<<3) | (unsigned((texture9[125]<=420))<<4)];
    d+=f4_3[(unsigned((texture9[131]<=194))<<0) | (unsigned((raw<=307))<<1) | (unsigned((c<=34))<<2) | (unsigned((raw<=439))<<3) | (unsigned((texture9[139]<=155))<<4)];
    d+=f4_4[(unsigned((texture9[139]<=125))<<0) | (unsigned((raw<=111))<<1) | (unsigned((texture9[139]<=126))<<2) | (unsigned((texture9[131]<=32))<<3) | (unsigned((texture9[127]<=56))<<4)];
    d+=f4_5[(unsigned((texture9[131]<=32))<<0) | (unsigned((raw<=312))<<1) | (unsigned((c<=34))<<2) | (unsigned((texture9[125]<=277))<<3) | (unsigned((texture9[139]<=155))<<4)];
    return finish(raw,d);
  }
  case 5: {
    int d=0;
    d+=f5_0[(unsigned((texture9[131]<=47))<<0) | (unsigned((c<=43))<<1) | (unsigned((texture9[125]<=399))<<2) | (unsigned((raw<=149))<<3) | (unsigned((c<=59))<<4)];
    d+=f5_1[(unsigned((texture9[131]<=52))<<0) | (unsigned((raw<=33))<<1) | (unsigned((texture9[125]<=144))<<2) | (unsigned((c<=43))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f5_2[(unsigned((texture9[131]<=52))<<0) | (unsigned((raw<=177))<<1) | (unsigned((c<=51))<<2) | (unsigned((texture9[125]<=144))<<3) | (unsigned((raw<=3))<<4)];
    d+=f5_3[(unsigned((texture9[125]<=399))<<0) | (unsigned((raw<=126))<<1) | (unsigned((texture9[136]<=31))<<2) | (unsigned((c<=47))<<3) | (unsigned((c<=57))<<4)];
    d+=f5_4[(unsigned((texture9[131]<=52))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=43))<<2) | (unsigned((c<=58))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f5_5[(unsigned((texture9[125]<=399))<<0) | (unsigned((c<=55))<<1) | (unsigned((c<=58))<<2) | (unsigned((raw<=10))<<3) | (unsigned((texture9[136]<=31))<<4)];
    return finish(raw,d);
  }
  case 6: {
    int d=0;
    d+=f6_0[(unsigned((texture9[137]<=31))<<0) | (unsigned((c<=79))<<1) | (unsigned((texture9[124]<=456))<<2) | (unsigned((raw<=33))<<3) | (unsigned((texture9[123]<=681))<<4)];
    d+=f6_1[(unsigned((texture9[137]<=31))<<0) | (unsigned((c<=71))<<1) | (unsigned((raw<=254))<<2) | (unsigned((texture9[124]<=634))<<3) | (unsigned((texture9[137]<=30))<<4)];
    d+=f6_2[(unsigned((texture9[124]<=537))<<0) | (unsigned((c<=76))<<1) | (unsigned((raw<=10))<<2) | (unsigned((raw<=47))<<3) | (unsigned((texture9[123]<=681))<<4)];
    d+=f6_3[(unsigned((texture9[137]<=31))<<0) | (unsigned((raw<=278))<<1) | (unsigned((raw<=254))<<2) | (unsigned((c<=71))<<3) | (unsigned((texture9[124]<=456))<<4)];
    d+=f6_4[(unsigned((texture9[137]<=30))<<0) | (unsigned((c<=70))<<1) | (unsigned((texture9[124]<=634))<<2) | (unsigned((texture9[123]<=681))<<3) | (unsigned((raw<=65))<<4)];
    d+=f6_5[(unsigned((texture9[137]<=31))<<0) | (unsigned((raw<=278))<<1) | (unsigned((c<=89))<<2) | (unsigned((texture9[124]<=634))<<3) | (unsigned((raw<=33))<<4)];
    return finish(raw,d);
  }
  case 7: {
    int d=0;
    d+=f7_0[(unsigned((texture9[124]<=8))<<0) | (unsigned((raw<=19))<<1) | (unsigned((texture9[125]<=59))<<2) | (unsigned((c<=118))<<3) | (unsigned((texture9[124]<=996))<<4)];
    d+=f7_1[(unsigned((texture9[131]<=55))<<0) | (unsigned((raw<=92))<<1) | (unsigned((c<=128))<<2) | (unsigned((texture9[124]<=558))<<3) | (unsigned((texture9[125]<=59))<<4)];
    d+=f7_2[(unsigned((texture9[124]<=8))<<0) | (unsigned((raw<=223))<<1) | (unsigned((c<=114))<<2) | (unsigned((c<=128))<<3) | (unsigned((c<=148))<<4)];
    d+=f7_3[(unsigned((texture9[131]<=154))<<0) | (unsigned((c<=121))<<1) | (unsigned((raw<=321))<<2) | (unsigned((texture9[124]<=996))<<3) | (unsigned((c<=148))<<4)];
    d+=f7_4[(unsigned((texture9[124]<=8))<<0) | (unsigned((raw<=300))<<1) | (unsigned((raw<=44))<<2) | (unsigned((c<=128))<<3) | (unsigned((texture9[125]<=59))<<4)];
    d+=f7_5[(unsigned((texture9[131]<=95))<<0) | (unsigned((raw<=44))<<1) | (unsigned((c<=121))<<2) | (unsigned((texture9[124]<=996))<<3) | (unsigned((raw<=223))<<4)];
    return finish(raw,d);
  }
  case 8: {
    int d=0;
    d+=f8_0[(unsigned((texture9[139]<=146))<<0) | (unsigned((texture9[125]<=71))<<1) | (unsigned((texture9[140]<=122))<<2) | (unsigned((raw<=337))<<3) | (unsigned((texture9[139]<=140))<<4)];
    d+=f8_1[(unsigned((texture9[139]<=146))<<0) | (unsigned((texture9[125]<=73))<<1) | (unsigned((texture9[140]<=122))<<2) | (unsigned((raw<=132))<<3) | (unsigned((texture9[139]<=140))<<4)];
    d+=f8_2[(unsigned((texture9[139]<=146))<<0) | (unsigned((texture9[125]<=71))<<1) | (unsigned((texture9[140]<=122))<<2) | (unsigned((raw<=337))<<3) | (unsigned((texture9[140]<=123))<<4)];
    d+=f8_3[(unsigned((texture9[139]<=140))<<0) | (unsigned((raw<=132))<<1)];
    return finish(raw,d);
  }
  case 9: {
    int d=0;
    d+=f9_0[(unsigned((texture9[139]<=152))<<0) | (unsigned((raw<=1))<<1) | (unsigned((raw<=96))<<2) | (unsigned((texture9[131]<=79))<<3) | (unsigned((texture9[136]<=24))<<4)];
    d+=f9_1[(unsigned((texture9[139]<=152))<<0) | (unsigned((raw<=1))<<1) | (unsigned((c<=169))<<2) | (unsigned((texture9[134]<=30))<<3) | (unsigned((raw<=13))<<4)];
    d+=f9_2[(unsigned((texture9[122]<=102))<<0) | (unsigned((texture9[139]<=152))<<1) | (unsigned((raw<=96))<<2) | (unsigned((c<=171))<<3) | (unsigned((raw<=204))<<4)];
    d+=f9_3[(unsigned((texture9[131]<=79))<<0) | (unsigned((raw<=3))<<1) | (unsigned((texture9[139]<=152))<<2) | (unsigned((texture9[124]<=160))<<3) | (unsigned((raw<=96))<<4)];
    d+=f9_4[(unsigned((texture9[122]<=102))<<0) | (unsigned((texture9[124]<=160))<<1) | (unsigned((raw<=247))<<2) | (unsigned((c<=171))<<3) | (unsigned((texture9[139]<=148))<<4)];
    return finish(raw,d);
  }
  case 10: {
    int d=0;
    d+=f10_0[(unsigned((texture9[139]<=143))<<0) | (unsigned((texture9[129]<=51))<<1) | (unsigned((texture9[125]<=971))<<2) | (unsigned((texture9[141]<=146))<<3) | (unsigned((raw<=329))<<4)];
    d+=f10_1[(unsigned((texture9[131]<=70))<<0) | (unsigned((c<=761))<<1) | (unsigned((texture9[125]<=1340))<<2) | (unsigned((texture9[141]<=146))<<3) | (unsigned((c<=716))<<4)];
    d+=f10_2[(unsigned((texture9[129]<=51))<<0) | (unsigned((texture9[134]<=29))<<1) | (unsigned((raw<=362))<<2) | (unsigned((texture9[136]<=31))<<3) | (unsigned((texture9[131]<=70))<<4)];
    d+=f10_3[(unsigned((texture9[125]<=851))<<0) | (unsigned((texture9[139]<=143))<<1) | (unsigned((c<=761))<<2) | (unsigned((raw<=178))<<3) | (unsigned((texture9[131]<=70))<<4)];
    d+=f10_4[(unsigned((texture9[134]<=29))<<0) | (unsigned((texture9[125]<=433))<<1) | (unsigned((texture9[136]<=31))<<2) | (unsigned((texture9[129]<=51))<<3) | (unsigned((c<=716))<<4)];
    d+=f10_5[(unsigned((texture9[125]<=1340))<<0) | (unsigned((raw<=407))<<1) | (unsigned((texture9[136]<=31))<<2) | (unsigned((raw<=281))<<3) | (unsigned((texture9[139]<=146))<<4)];
    d+=f10_6[(unsigned((texture9[139]<=143))<<0) | (unsigned((texture9[139]<=146))<<1) | (unsigned((texture9[141]<=146))<<2) | (unsigned((texture9[131]<=85))<<3) | (unsigned((raw<=281))<<4)];
    d+=f10_7[(unsigned((texture9[134]<=29))<<0) | (unsigned((raw<=178))<<1) | (unsigned((texture9[131]<=85))<<2) | (unsigned((texture9[136]<=31))<<3) | (unsigned((texture9[125]<=971))<<4)];
    d+=f10_8[(unsigned((texture9[125]<=433))<<0) | (unsigned((texture9[134]<=27))<<1) | (unsigned((raw<=329))<<2) | (unsigned((texture9[142]<=32))<<3) | (unsigned((texture9[139]<=143))<<4)];
    d+=f10_9[(unsigned((texture9[129]<=51))<<0) | (unsigned((texture9[125]<=1340))<<1) | (unsigned((texture9[142]<=32))<<2) | (unsigned((raw<=407))<<3) | (unsigned((texture9[125]<=971))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f10_10[(unsigned((texture9[142]<=32))<<0) | (unsigned((raw<=407))<<1) | (unsigned((c<=716))<<2) | (unsigned((texture9[129]<=51))<<3) | (unsigned((texture9[131]<=70))<<4)];
    d+=f10_11[(unsigned((texture9[134]<=27))<<0) | (unsigned((c<=761))<<1) | (unsigned((texture9[125]<=851))<<2) | (unsigned((raw<=329))<<3) | (unsigned((texture9[142]<=32))<<4)];
    return finish(raw,d);
  }
  case 11: {
    int d=0;
    d+=f11_0[(unsigned((texture9[141]<=144))<<0) | (unsigned((raw<=4))<<1) | (unsigned((raw<=48))<<2) | (unsigned((raw<=9))<<3)];
    d+=f11_1[(unsigned((texture9[141]<=144))<<0) | (unsigned((raw<=4))<<1)];
    return finish(raw,d);
  }
  case 13: {
    int d=0;
    d+=f13_0[(unsigned((texture9[139]<=151))<<0) | (unsigned((texture9[136]<=26))<<1) | (unsigned((c<=556))<<2) | (unsigned((c<=590))<<3) | (unsigned((texture9[124]<=700))<<4)];
    d+=f13_1[(unsigned((texture9[139]<=151))<<0) | (unsigned((texture9[136]<=26))<<1) | (unsigned((c<=556))<<2) | (unsigned((c<=590))<<3) | (unsigned((texture9[124]<=700))<<4)];
    d+=f13_2[(unsigned((texture9[139]<=151))<<0) | (unsigned((texture9[136]<=26))<<1)];
    d+=f13_3[(unsigned((texture9[136]<=26))<<0) | (unsigned((texture9[139]<=151))<<1)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((texture9[136]<=26))<<0) | (unsigned((c<=556))<<1) | (unsigned((texture9[139]<=151))<<2) | (unsigned((texture9[124]<=700))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_5[(unsigned((texture9[136]<=26))<<0) | (unsigned((c<=556))<<1) | (unsigned((texture9[139]<=151))<<2) | (unsigned((texture9[124]<=700))<<3) | (unsigned((c<=590))<<4)];
    return finish(raw,d);
  }
  case 14: {
    int d=0;
    d+=f14_0[(unsigned((texture9[129]<=345))<<0) | (unsigned((c<=1221))<<1) | (unsigned((c<=1220))<<2) | (unsigned((raw<=301))<<3)];
    d+=f14_1[(unsigned((texture9[129]<=345))<<0) | (unsigned((c<=1221))<<1) | (unsigned((c<=1220))<<2) | (unsigned((raw<=301))<<3)];
    d+=f14_2[(unsigned((texture9[129]<=345))<<0)];
    return finish(raw,d);
  }
  case 15: {
    int d=0;
    d+=f15_0[(unsigned((texture9[125]<=937))<<0) | (unsigned((raw<=1))<<1) | (unsigned((c<=1243))<<2) | (unsigned((c<=1245))<<3) | (unsigned((raw<=0))<<4)];
    d+=f15_1[(unsigned((texture9[125]<=937))<<0) | (unsigned((c<=1238))<<1) | (unsigned((raw<=109))<<2) | (unsigned((c<=1243))<<3) | (unsigned((raw<=53))<<4)];
    return finish(raw,d);
  }
  case 17: {
    int d=0;
    d+=f17_0[(unsigned((texture9[128]<=279))<<0) | (unsigned((raw<=34))<<1) | (unsigned((c<=1309))<<2) | (unsigned((raw<=141))<<3) | (unsigned((raw<=87))<<4)];
    d+=f17_1[(unsigned((texture9[128]<=279))<<0) | (unsigned((raw<=12))<<1) | (unsigned((c<=1322))<<2) | (unsigned((raw<=195))<<3) | (unsigned((c<=1318))<<4)];
    d+=f17_2[(unsigned((texture9[128]<=279))<<0) | (unsigned((raw<=39))<<1) | (unsigned((c<=1322))<<2) | (unsigned((c<=1318))<<3) | (unsigned((raw<=141))<<4)];
    return finish(raw,d);
  }
  case 19: {
    int d=0;
    d+=f19_0[(unsigned((texture9[139]<=142))<<0) | (unsigned((raw<=156))<<1) | (unsigned((c<=1343))<<2) | (unsigned((texture9[141]<=133))<<3) | (unsigned((raw<=26))<<4)];
    d+=f19_1[(unsigned((texture9[131]<=98))<<0) | (unsigned((raw<=60))<<1) | (unsigned((texture9[141]<=133))<<2) | (unsigned((c<=1262))<<3) | (unsigned((c<=1261))<<4)];
    d+=f19_2[(unsigned((texture9[139]<=142))<<0) | (unsigned((c<=1344))<<1) | (unsigned((raw<=164))<<2) | (unsigned((c<=1259))<<3) | (unsigned((texture9[131]<=98))<<4)];
    d+=f19_3[(unsigned((texture9[141]<=133))<<0) | (unsigned((c<=1344))<<1) | (unsigned((raw<=26))<<2) | (unsigned((raw<=358))<<3) | (unsigned((c<=1291))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 8 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=8;
const unsigned identity=0xCF08u;
const char revision[]="E10-M1-ST1 id=08 module=P scope=-1 run=P";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={0,0,-29,56,0,0,0,0,0,0,-18,96,0,0,0,0,-43,0,-16,44,-20,0,3,0,-51,0,21,-12,-19,0,7,0};
constexpr int8_t f0_1[]={-7,0,0,0,2,0,-5,22,0,0,0,0,23,0,0,41,-35,0,-74,0,-26,0,0,0,2,0,-11,0,9,0,-16,0};
constexpr int8_t f0_2[]={-33,0,-3,0,0,0,-2,0,0,0,0,0,0,0,0,0,2,0,12,0,0,0,0,0,-15,19,-1,0,0,0,0,0};
constexpr int8_t f0_3[]={0,-12,38,-1,0,0,0,0,0,0,-46,2,0,0,0,0,0,-4,-6,2,0,-71,-35,-10,0,0,8,10,0,0,-5,1};
constexpr int8_t f0_4[]={0,0,-2,-6,0,0,0,0,-7,0,0,-14,0,0,0,0,0,0,3,3,0,0,-5,-6,-22,2,2,-5,-9,56,9,-12};
constexpr int8_t f0_5[]={0,0,0,0,-1,0,36,68,0,42,0,-10,-16,2,-3,1,-3,33,-1,-5,-5,18,2,2,-7,0,0,0,-33,6,-11,-6};
constexpr int8_t f0_6[]={5,-2,13,2,0,0,-2,1,1,3,-10,6,0,0,-3,-4,-30,4,-20,-9,0,0,-2,-1,-37,-5,56,8,0,0,-5,3};
constexpr int8_t f0_7[]={-9,3,5,-1,-7,8,-3,-8,0,3,0,0,-1,-1,-1,5,0,-2,0,3,0,-11,0,-18,0,-6,0,-1,0,9,0,-3};
constexpr int8_t f0_8[]={-9,-17,0,13,-3,0,-4,0,-12,1,1,-4,2,27,13,-27,0,0,-3,-13,0,0,-2,0,0,0,2,-2,0,0,-1,-4};
constexpr int8_t f0_9[]={8,-6,0,0,11,3,18,2,-3,1,0,0,3,-3,-2,1,-7,5,0,0,0,1,-35,-3,0,-1,0,0,0,-4,-2,3};
constexpr int8_t f0_10[]={-9,0,17,2,14,-8,1,-4,0,0,0,0,-5,-5,1,0,0,0,4,2,0,0,10,8,0,0,0,0,10,0,-1,0};
constexpr int8_t f1_0[]={-5,10,0,37,0,0,0,0,0,0,25,0,0,0,0,0,-2,-16,7,1,-1,0,-71,0,15,-18,13,1,9,0,-16,0};
constexpr int8_t f1_1[]={-1,0,0,0,1,0,0,0,-12,-12,0,0,18,-7,-4,23,10,0,0,0,-4,0,0,0,-1,9,0,0,3,-9,0,-1};
constexpr int8_t f1_2[]={-2,1,-5,-1,-24,-31,21,0,12,0,26,8,-3,2,32,83,0,0,4,1,0,0,3,-13,0,0,12,-2,0,0,-7,-19};
constexpr int8_t f1_3[]={-3,0,-8,-17,-3,3,5,-3,0,0,2,0,0,0,0,-53,2,3,2,-6,-1,9,12,0,0,0,3,0,0,0,0,-8};
constexpr int8_t f1_4[]={0,2,-5,-1,-15,-27,-9,0,1,-1,7,1,-6,3,18,55,0,0,1,-3,0,0,6,-12,0,0,3,1,0,0,-4,-10};
constexpr int8_t f1_5[]={0,18,0,-1,0,0,0,-2,0,0,-7,20,-1,8,7,-17,0,-5,0,-21,0,0,0,-18,0,-2,0,-10,-9,0,0,1};
constexpr int8_t f1_6[]={-1,0,11,-9,0,0,0,0,0,0,-1,0,0,0,0,0,7,1,2,-18,21,-6,3,1,0,0,-5,23,0,0,3,-1};
constexpr int8_t f1_7[]={-1,1,1,-7,-12,11,4,5,0,0,0,0,15,31,1,-4,0,0,0,0,-10,2,-4,0,0,0,0,0,-22,-12,-5,-8};
constexpr int8_t f1_8[]={0,1,0,1,0,0,0,5,0,-9,0,0,3,18,3,-4,0,-8,0,-2,0,0,0,42,0,-15,0,1,0,0,0,0};
constexpr int8_t f2_0[]={-5,17,-16,9,0,23,0,35,7,5,-7,9,0,-6,0,38,-17,5,-44,-8,0,0,0,-29,17,24,-8,2,0,0,0,-13};
constexpr int8_t f2_1[]={-3,0,4,0,-1,0,2,0,0,0,0,0,0,0,0,0,-3,0,18,9,-3,0,24,50,-10,0,-1,-12,-2,0,2,-5};
constexpr int8_t f2_2[]={0,0,0,0,-10,0,0,0,10,0,0,0,5,0,0,0,5,0,4,0,7,0,15,0,-1,24,-5,3,-3,45,1,-33};
constexpr int8_t f2_3[]={6,0,3,0,-2,0,-1,0,-20,0,-2,0,4,0,1,0,10,0,18,0,-15,-8,23,30,-29,0,-5,0,0,0,-20,10};
constexpr int8_t f2_4[]={-23,0,-4,8,-1,5,1,-4,-20,-13,10,-26,-2,5,5,8,0,0,0,0,1,30,15,9,0,0,0,0,2,1,6,22};
constexpr int8_t f2_5[]={-5,6,0,0,11,2,0,0,0,2,0,0,3,-22,0,0,16,-20,-12,-8,1,-7,13,0,0,0,-1,3,3,9,-18,29};
constexpr int8_t f2_6[]={11,7,0,0,-7,1,2,1,-14,-31,-19,2,-5,3,4,-1,7,12,11,-6,-5,-25,-56,-36,-12,12,0,31,-3,2,-4,1};
constexpr int8_t f2_7[]={0,0,-12,0,-1,0,1,0,6,0,3,0,-12,0,0,0,1,0,8,0,1,0,0,0,-2,-4,9,25,-40,2,-9,5};
constexpr int8_t f3_0[]={-7,6,-8,0,-14,-22,-3,-6,-6,29,3,6,-6,59,9,-35,17,30,-23,0,-14,1,-1,-93,3,44,5,3,-11,79,13,-80};
constexpr int8_t f3_1[]={9,17,-8,0,0,26,0,17,0,17,6,9,0,40,0,-17,-5,3,-1,3,0,34,0,-24,-3,17,6,3,0,53,0,-35};
constexpr int8_t f3_2[]={6,-4,18,-26,0,11,0,27,-6,7,-6,3,0,0,0,-54,-15,5,-4,1,0,21,0,-3,-2,8,2,3,0,55,0,-15};
constexpr int8_t f3_3[]={-19,-8,0,10,1,-5,-2,2,25,2,1,33,-5,-10,0,-6,-12,-13,-6,8,0,0,3,7,-12,0,-5,40,-10,-5,7,-12};
constexpr int8_t f3_4[]={-5,1,1,3,4,6,-8,-1,-3,-36,-3,4,0,-21,10,5,0,0,0,-1,0,0,0,-2,0,0,8,4,0,0,5,-7};
constexpr int8_t f3_5[]={0,5,0,0,0,0,0,0,-11,11,18,11,0,0,0,0,4,-5,5,8,-1,15,0,-8,10,10,17,8,30,40,-16,-20};
constexpr int8_t f4_0[]={-7,6,-7,0,-1,15,-6,11,0,0,0,0,0,0,0,0,3,7,-7,1,22,26,-16,2,-4,5,-12,1,-4,19,-17,15};
constexpr int8_t f4_1[]={3,-2,-16,-45,9,8,17,-20,-6,-2,4,9,-6,-7,-5,3,0,-1,0,-1,13,1,-5,0,-1,0,-2,5,-6,-8,-10,6};
constexpr int8_t f4_2[]={-3,-2,-6,-6,-1,0,2,2,-3,1,-1,-3,-1,-5,-5,4,2,2,-8,6,-2,0,3,6,3,1,13,6,-5,2,7,8};
constexpr int8_t f4_3[]={-16,-21,0,0,1,-1,9,5,7,-8,0,0,0,0,30,-11,2,-8,0,0,-1,1,-2,-14,-6,-32,0,0,3,0,-6,34};
constexpr int8_t f4_4[]={16,-38,30,12,-34,14,2,17,3,12,-2,-1,4,0,-1,1,-8,-14,-1,4,-2,7,-18,14,3,6,0,0,6,-4,-1,1};
constexpr int8_t f5_0[]={5,0,-4,-15,0,0,0,0,11,0,-12,-38,19,0,8,-24,3,0,-5,-28,0,0,0,0,7,0,-8,-24,25,0,13,-17};
constexpr int8_t f5_1[]={4,-17,1,0,16,-2,1,0,-30,-43,14,0,79,-8,-6,0,0,0,0,0,0,0,0,0,-4,-14,4,0,17,-4,13,0};
constexpr int8_t f5_2[]={2,0,1,0,1,8,1,-12,-1,0,22,0,-5,-44,-3,-34,0,0,0,0,0,0,0,0,-2,0,5,0,0,-5,-2,-7};
constexpr int8_t f5_3[]={1,-1,1,-7,0,23,5,32,0,0,0,0,1,-14,1,-4,0,0,-24,-21,0,0,0,0,0,0,0,0,0,0,96,30};
constexpr int8_t f5_4[]={0,-7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,18,0,0,0,0,0,0,-1,-14,0,0,0,30,1,-8};
constexpr int8_t f5_5[]={-1,1,0,0,15,-15,0,0,0,0,0,0,-1,1,0,0,-1,1,-12,12,41,-5,36,26,0,0,0,0,2,-1,0,3};
constexpr int8_t f5_6[]={0,-3,3,24,0,0,3,-2,0,0,0,0,0,0,0,0,-1,6,16,-8,0,0,-20,-30,0,-8,2,18,0,0,3,2};
constexpr int8_t f6_0[]={2,-1,22,-6,-38,4,-6,-38,1,-3,28,21,0,0,0,0,3,6,-10,5,-5,21,23,-30,-4,-1,29,45,0,0,0,0};
constexpr int8_t f6_1[]={-1,-2,0,0,16,1,0,0,4,-1,0,0,0,0,0,0,3,4,5,-4,-47,6,-14,-23,-3,-3,8,10,0,0,0,0};
constexpr int8_t f6_2[]={0,-1,0,0,0,0,0,0,5,3,0,0,32,9,0,0,2,-1,-11,4,0,0,0,0,24,-16,-8,17,9,14,-27,-43};
constexpr int8_t f6_3[]={-8,4,0,0,1,-2,-4,1,2,-3,0,0,1,1,6,4,5,-4,0,0,2,0,0,1,3,-3,0,0,-1,2,-16,-4};
constexpr int8_t f7_0[]={-26,0,-3,-2,0,0,0,0,0,0,12,21,0,0,0,0,0,0,6,-8,0,0,18,9,0,0,77,30,0,0,0,38};
constexpr int8_t f7_1[]={-5,3,-6,1,-20,2,-6,-1,-11,0,2,1,-11,1,-8,-10,0,0,3,-8,0,0,6,10,0,0,2,-3,0,0,-7,2};
constexpr int8_t f7_2[]={-5,1,-2,-7,0,0,0,0,8,-6,-2,5,-14,3,12,1,-5,0,11,0,0,0,0,0,-18,-6,-6,0,-8,-2,17,1};
constexpr int8_t f8_0[]={3,13,-1,15,12,0,-2,0};
constexpr int8_t f8_1[]={1,9};
constexpr int8_t f9_0[]={10,-8,0,-14,0,0,0,0,-11,6,-31,-14,34,96,7,-13,6,0,4,-4,0,0,0,0,-2,10,-16,3,24,96,55,-24};
constexpr int8_t f9_1[]={-1,0,4,1,20,0,-7,8,10,0,38,64,0,0,0,0,-1,0,-2,-3,9,0,-15,4,-9,0,-20,27,0,0,0,0};
constexpr int8_t f9_2[]={3,-5,34,74,-2,0,-1,-15,-1,6,-5,21,-9,2,24,-6,-3,4,66,17,13,1,-1,-13,-5,2,43,87,-5,-2,40,21};
constexpr int8_t f9_3[]={27,-4,0,0,20,2,0,-1,1,-23,0,1,20,-9,0,0,-23,-23,0,-1,-4,9,0,-3,-7,-21,0,0,52,-15,0,5};
constexpr int8_t f9_4[]={9,0,-4,0,-9,0,4,13,0,0,-2,0,-1,1,17,7,11,0,-14,0,-15,-4,19,2,6,0,-9,0,-3,1,-28,-2};
constexpr int8_t f9_5[]={-1,-5,-2,-8,21,13,0,0,0,-2,0,-2,0,0,0,0,4,-8,51,-22,12,-6,0,0,0,-1,0,39,0,1,0,0};
constexpr int8_t f9_6[]={-32,7,5,4,8,-1,0,-2,15,-1,6,24,22,-11,-5,4,10,4,0,-3,24,12,1,1,-4,-3,-2,-3,33,-16,4,10};
constexpr int8_t f9_7[]={-8,-7,-2,1,4,2,-6,3,16,3,-6,7,-16,-13,7,19,0,-3,2,3,0,0,-11,-1,14,-5,-1,0,-2,1,7,18};
constexpr int8_t f10_0[]={-96,33,5,18,0,-4,0,-2,34,-1,15,-26,0,14,0,-1,2,-4,3,0,0,-9,0,-2,1,1,16,8,0,-9,0,-2};
constexpr int8_t f10_1[]={-41,10,-1,-3,20,-3,2,0,0,0,0,0,0,0,0,0,8,0,9,-2,7,-1,-6,0,0,2,-8,1,32,-2,8,0};
constexpr int8_t f10_2[]={4,-7,2,0,4,-2,-10,1,0,-3,-3,0,-2,-5,-12,-10,-14,-12,4,0,16,9,-9,1,10,-8,5,0,-4,7,10,2};
constexpr int8_t f10_3[]={-2,0,0,0,4,0,0,0,13,0,0,0,-17,-1,0,0,8,0,-2,0,-1,0,0,0,17,-2,1,0,5,0,-2,1};
constexpr int8_t f10_4[]={1,0,0,0,12,0,0,0,1,0,0,0,-14,0,9,0,2,0,0,0,-7,0,0,0,3,-1,0,0,-5,1,-3,0};
constexpr int8_t f11_0[]={-17,0,-9,0,-9,9,15,0,7,0,2,0,4,68,56,0,0,0,5,0,0,0,0,0,0,0,-5,0,0,0,0,0};
constexpr int8_t f11_1[]={-8,0,-4,0,-4,4,8,0,0,0,0,0,0,0,0,0,-8,0,13,0,-3,6,-13,0,5,0,-7,0,13,17,54,0};
constexpr int8_t f11_2[]={-24,-12,-2,2,6,0,0,0,0,0,3,1,0,0,40,0,0,0,0,0,-11,0,6,0,0,0,0,0,0,0,-3,0};
constexpr int8_t f13_0[]={2,-14,4,1,0,0,0,0,27,-7,7,-2,0,0,0,0,-15,-11,9,-3,10,-5,0,-2,-10,-7,38,4,13,-10,4,0};
constexpr int8_t f13_1[]={10,0,-3,0,-3,0,-1,0,8,0,11,0,3,0,4,0,5,-6,11,1,-2,-6,5,-1,3,0,5,-2,5,-5,-18,0};
constexpr int8_t f13_2[]={1,-6,-5,2,1,-2,-20,-1,36,-3,-16,4,3,0,-20,-7,0,0,0,0,0,0,0,0,0,0,2,-1,0,0,5,0};
constexpr int8_t f13_3[]={-1,0,1,0,0,0,-4,0,5,1,-3,-1,0,0,8,0,3,0,0,0,31,0,1,0,2,-1,-3,0,-29,-29,1,0};
constexpr int8_t f13_4[]={-4,14,0,-6,-2,-11,1,1,0,0,0,0,0,0,0,0,27,96,-17,-28,-1,-21,0,1,1,12,9,-8,1,-11,3,-5};
constexpr int8_t f13_5[]={0,-12,0,0,-2,-2,0,0,3,-3,0,0,0,1,0,0,-20,67,-7,19,-2,0,3,-4,2,-17,3,0,-2,1,4,-2};
constexpr int8_t f13_6[]={-2,0,0,0,-19,0,2,-1,0,0,0,0,3,0,1,-15,8,10,0,0,-52,-16,1,-12,-1,1,0,0,0,-11,0,-1};
constexpr int8_t f14_0[]={0,0,0,0,-1,-96,-13,0,0,0,0,0,2,-81,-15,-66,-26,0,-49,0,7,0,12,0,-2,0,-2,0,1,0,-12,0};
constexpr int8_t f14_1[]={-1,-63,3,-66,-3,0,-3,0,-6,0,0,0,-2,0,3,0,-9,-53,-5,-38,12,0,-14,0,-6,0,-5,0,9,0,-15,0};
constexpr int8_t f14_2[]={-11,0,-3,-32,0,0,0,0,-5,0,-1,-55,34,0,0,-47,-12,0,2,-55,0,0,0,0,0,0,0,-57,10,0,4,-48};
constexpr int8_t f14_3[]={0,-54};
constexpr int8_t f14_4[]={0,-51};
constexpr int8_t f14_5[]={0,-49};
constexpr int8_t f14_6[]={0,-42,-3,-21,0,0,0,0,1,-40,13,-3,0,0,0,0,1,0,2,0,1,0,4,0,1,0,-46,0,-1,0,-13,0};
constexpr int8_t f14_7[]={0,-44};
constexpr int8_t f14_8[]={0,-40};
constexpr int8_t f14_9[]={0,-36};
constexpr int8_t f14_10[]={0,-32};
constexpr int8_t f14_11[]={0,-27};
constexpr int8_t f15_0[]={-5,-7,0,8,0,23,0,52,-14,-5,0,-3,0,-14,0,-22,-10,-10,-5,-10,0,-8,0,-8,-17,2,-2,5,0,0,0,76};
constexpr int8_t f15_1[]={3,-11,-9,-10,-7,0,-15,-18,-9,0,-6,0,7,0,62,0,4,4,-2,-16,3,0,-5,-10,0,0,-1,0,-14,0,8,0};
constexpr int8_t f15_2[]={20,-8,-34,-6,-2,5,2,15,-11,0,-16,-24,7,46,-8,-12,1,8,-30,-18,-2,1,-4,-7,59,-12,-4,-10,-11,3,4,1};
constexpr int8_t f15_3[]={0,-62,27,6,-57,-1,-5,0,0,0,0,0,0,0,-2,43,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,5};
constexpr int8_t f15_4[]={-3,-12,-3,3,0,-12,-3,-1,0,0,-21,-3,0,0,30,31,0,-5,0,4,10,7,-2,0,0,0,-10,-2,0,0,6,-3};
constexpr int8_t f15_5[]={-22,11,0,0,-2,-2,26,-22,-2,21,0,0,0,-1,-2,-13,0,0,0,0,-1,0,-2,0,0,0,0,0,0,0,1,0};
constexpr int8_t f16_0[]={7,-1,6,0};
constexpr int8_t f16_1[]={3,0};
constexpr int8_t f17_0[]={0,-8,0,13,-30,-1,-15,6,0,-40,0,-21,-37,-14,3,25,0,0,0,0,-22,-1,13,18,0,0,0,0,22,4,0,22};
constexpr int8_t f17_1[]={0,-2,0,0,0,-24,0,0,1,-3,0,0,0,-3,0,0,0,23,0,-23,0,-6,0,48,4,7,96,-15,20,13,21,12};
constexpr int8_t f17_2[]={0,-1,-18,0,0,-17,26,1,0,0,-13,6,0,0,0,-16,0,-5,-4,0,0,-14,-34,0,0,0,5,1,0,0,0,-19};
constexpr int8_t f17_3[]={25,7,-16,2,0,0,0,0,13,11,-2,-3,-2,-1,-4,5,3,-2,6,-2,0,0,0,0,-20,10,-16,1,-3,-23,12,6};
constexpr int8_t f17_4[]={1,-1,1,3,-3,3,1,-8,0,0,0,0,0,0,0,0,-6,1,1,-10,3,-4,2,-1,-6,-5,27,12,1,1,-1,-3};
constexpr int8_t f17_5[]={-4,1,0,0,-3,2,0,0,0,0,0,0,0,-2,0,0,1,0,5,3,-15,-6,27,26,0,-1,0,2,0,7,0,10};
constexpr int8_t f19_0[]={-6,-11,0,-7,5,-96,-1,-30,-3,0,-5,0,27,0,-15,0,0,0,1,-14,0,0,0,2,0,0,-16,0,0,0,11,0};
constexpr int8_t f19_1[]={1,10,1,-5,-8,-73,-2,-62,0,0,0,0,-1,-68,0,2,-3,0,-1,0,12,0,7,0,0,0,0,0,1,0,-1,0};
constexpr int8_t f19_2[]={-7,5,0,0,0,22,0,0,3,1,13,-8,0,4,0,-21,-3,-1,0,0,0,7,0,0,-4,0,10,4,0,0,0,-17};
constexpr int8_t f19_3[]={1,0,6,0,0,-1,-8,-27,-4,0,3,0,6,-10,0,-18,-1,0,0,0,1,2,0,0,10,0,0,0,-4,11,0,0};
constexpr int8_t f19_4[]={-11,8,0,-15,-4,-2,7,0,-6,-1,15,-1,0,1,29,6,0,0,16,-6,0,0,6,2,0,0,9,-1,0,0,-14,0};
constexpr int8_t f19_5[]={-6,0,0,0,0,0,0,0,-21,0,0,0,0,0,0,0,-46,30,44,7,0,0,-41,-3,-36,-17,25,-7,0,0,-2,1};
constexpr int8_t f19_6[]={-11,-10,-1,0,-33,-24,5,-10,0,0,0,0,-10,13,3,-3,0,0,-2,0,0,0,9,-1,0,0,0,0,0,0,-2,1};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.phase!=0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q44=uint16_t(this->a.bt);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f0_0[(unsigned((q47<=4))<<0) | (unsigned((q44<=2))<<1) | (unsigned((q68<=12))<<2) | (unsigned((raw<=97))<<3) | (unsigned((q68<=14))<<4)];
    d+=f0_1[(unsigned((q47<=4))<<0) | (unsigned((q47<=11))<<1) | (unsigned((q44<=1))<<2) | (unsigned((c<=1))<<3) | (unsigned((q68<=8))<<4)];
    d+=f0_2[(unsigned((q47<=4))<<0) | (unsigned((q68<=12))<<1) | (unsigned((q68<=10))<<2) | (unsigned((q44<=0))<<3) | (unsigned((q44<=1))<<4)];
    d+=f0_3[(unsigned((q44<=2))<<0) | (unsigned((c<=6))<<1) | (unsigned((q68<=8))<<2) | (unsigned((c<=1))<<3) | (unsigned((q68<=12))<<4)];
    d+=f0_4[(unsigned((q47<=11))<<0) | (unsigned((q68<=14))<<1) | (unsigned((raw<=112))<<2) | (unsigned((q44<=1))<<3) | (unsigned((raw<=224))<<4)];
    d+=f0_5[(unsigned((q47<=59))<<0) | (unsigned((raw<=391))<<1) | (unsigned((c<=5))<<2) | (unsigned((q68<=10))<<3) | (unsigned((q42<=3))<<4)];
    d+=f0_6[(unsigned((q44<=2))<<0) | (unsigned((q68<=11))<<1) | (unsigned((q68<=10))<<2) | (unsigned((raw<=159))<<3) | (unsigned((q47<=18))<<4)];
    d+=f0_7[(unsigned((q47<=59))<<0) | (unsigned((raw<=268))<<1) | (unsigned((q42<=3))<<2) | (unsigned((q44<=1))<<3) | (unsigned((q47<=18))<<4)];
    d+=f0_8[(unsigned((q47<=11))<<0) | (unsigned((q68<=14))<<1) | (unsigned((raw<=112))<<2) | (unsigned((c<=1))<<3) | (unsigned((q68<=8))<<4)];
    d+=f0_9[(unsigned((q44<=2))<<0) | (unsigned((raw<=205))<<1) | (unsigned((raw<=268))<<2) | (unsigned((q68<=12))<<3) | (unsigned((q47<=18))<<4)];
    d+=f0_10[(unsigned((q68<=10))<<0) | (unsigned((c<=7))<<1) | (unsigned((raw<=439))<<2) | (unsigned((raw<=350))<<3) | (unsigned((q47<=18))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q40=uint16_t(this->a.lw);
    const uint16_t q41=uint16_t(this->a.lh);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q69=uint16_t(clip(16+w-h));
    int d=0;
    d+=f1_0[(unsigned((q69<=15))<<0) | (unsigned((q41<=5))<<1) | (unsigned((c<=15))<<2) | (unsigned((raw<=220))<<3) | (unsigned((c<=22))<<4)];
    d+=f1_1[(unsigned((q69<=15))<<0) | (unsigned((q47<=33))<<1) | (unsigned((c<=22))<<2) | (unsigned((q47<=62))<<3) | (unsigned((q40<=5))<<4)];
    d+=f1_2[(unsigned((q40<=6))<<0) | (unsigned((q47<=62))<<1) | (unsigned((c<=13))<<2) | (unsigned((raw<=204))<<3) | (unsigned((q47<=33))<<4)];
    d+=f1_3[(unsigned((q40<=5))<<0) | (unsigned((c<=20))<<1) | (unsigned((q41<=5))<<2) | (unsigned((c<=15))<<3) | (unsigned((raw<=332))<<4)];
    d+=f1_4[(unsigned((q40<=6))<<0) | (unsigned((q47<=62))<<1) | (unsigned((c<=13))<<2) | (unsigned((raw<=332))<<3) | (unsigned((q47<=33))<<4)];
    d+=f1_5[(unsigned((q41<=7))<<0) | (unsigned((c<=12))<<1) | (unsigned((raw<=412))<<2) | (unsigned((q47<=33))<<3) | (unsigned((q40<=6))<<4)];
    d+=f1_6[(unsigned((q40<=5))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=131))<<2) | (unsigned((c<=13))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_7[(unsigned((q41<=5))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=131))<<2) | (unsigned((raw<=81))<<3) | (unsigned((q47<=33))<<4)];
    d+=f1_8[(unsigned((q41<=7))<<0) | (unsigned((raw<=432))<<1) | (unsigned((q47<=33))<<2) | (unsigned((q69<=16))<<3) | (unsigned((q40<=5))<<4)];
    return finish(raw,d);
  }
  case 2: {
    const uint16_t q13=uint16_t(this->a.qp);
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q46=uint16_t(this->a.part);
    const uint16_t q47=uint16_t(this->a.legal);
    int d=0;
    d+=f2_0[(unsigned((q42<=3))<<0) | (unsigned((q46<=1))<<1) | (unsigned((q42<=1))<<2) | (unsigned((raw<=401))<<3) | (unsigned((q47<=11))<<4)];
    d+=f2_1[(unsigned((q42<=0))<<0) | (unsigned((q42<=3))<<1) | (unsigned((c<=26))<<2) | (unsigned((q47<=11))<<3) | (unsigned((q47<=43))<<4)];
    d+=f2_2[(unsigned((q42<=0))<<0) | (unsigned((q47<=11))<<1) | (unsigned((raw<=195))<<2) | (unsigned((q46<=1))<<3) | (unsigned((q47<=62))<<4)];
    d+=f2_3[(unsigned((q42<=0))<<0) | (unsigned((c<=26))<<1) | (unsigned((q47<=62))<<2) | (unsigned((raw<=298))<<3) | (unsigned((q42<=1))<<4)];
    d+=f2_4[(unsigned((q13<=91))<<0) | (unsigned((q42<=3))<<1) | (unsigned((raw<=453))<<2) | (unsigned((q47<=43))<<3) | (unsigned((raw<=72))<<4)];
    d+=f2_5[(unsigned((q13<=91))<<0) | (unsigned((q47<=11))<<1) | (unsigned((q42<=1))<<2) | (unsigned((raw<=453))<<3) | (unsigned((q47<=43))<<4)];
    d+=f2_6[(unsigned((q46<=1))<<0) | (unsigned((q47<=62))<<1) | (unsigned((raw<=401))<<2) | (unsigned((c<=26))<<3) | (unsigned((q42<=1))<<4)];
    d+=f2_7[(unsigned((q42<=0))<<0) | (unsigned((c<=26))<<1) | (unsigned((raw<=401))<<2) | (unsigned((q42<=1))<<3) | (unsigned((q47<=43))<<4)];
    return finish(raw,d);
  }
  case 3: {
    const uint16_t q7=uint16_t((uint8_t(a.skip)));
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q43=uint16_t(this->a.qt);
    const uint16_t q44=uint16_t(this->a.bt);
    const uint16_t q47=uint16_t(this->a.legal);
    int d=0;
    d+=f3_0[(unsigned((q42<=2))<<0) | (unsigned((c<=28))<<1) | (unsigned((q47<=47))<<2) | (unsigned((raw<=413))<<3) | (unsigned((q44<=0))<<4)];
    d+=f3_1[(unsigned((q42<=2))<<0) | (unsigned((c<=28))<<1) | (unsigned((q42<=1))<<2) | (unsigned((raw<=387))<<3) | (unsigned((q47<=62))<<4)];
    d+=f3_2[(unsigned((q42<=3))<<0) | (unsigned((c<=28))<<1) | (unsigned((q42<=1))<<2) | (unsigned((q47<=47))<<3) | (unsigned((raw<=462))<<4)];
    d+=f3_3[(unsigned((q42<=2))<<0) | (unsigned((raw<=443))<<1) | (unsigned((c<=29))<<2) | (unsigned((q47<=47))<<3) | (unsigned((q44<=0))<<4)];
    d+=f3_4[(unsigned((q42<=3))<<0) | (unsigned((q7<=1))<<1) | (unsigned((q44<=0))<<2) | (unsigned((raw<=268))<<3) | (unsigned((c<=28))<<4)];
    d+=f3_5[(unsigned((q42<=1))<<0) | (unsigned((c<=28))<<1) | (unsigned((raw<=354))<<2) | (unsigned((q43<=0))<<3) | (unsigned((raw<=376))<<4)];
    return finish(raw,d);
  }
  case 4: {
    const uint16_t q7=uint16_t((uint8_t(a.skip)));
    const uint16_t q44=uint16_t(this->a.bt);
    const uint16_t q46=uint16_t(this->a.part);
    const uint16_t q47=uint16_t(this->a.legal);
    int d=0;
    d+=f4_0[(unsigned((q7<=1))<<0) | (unsigned((q44<=0))<<1) | (unsigned((raw<=206))<<2) | (unsigned((q46<=0))<<3) | (unsigned((q46<=1))<<4)];
    d+=f4_1[(unsigned((q7<=1))<<0) | (unsigned((raw<=307))<<1) | (unsigned((q44<=0))<<2) | (unsigned((c<=34))<<3) | (unsigned((q46<=0))<<4)];
    d+=f4_2[(unsigned((q7<=1))<<0) | (unsigned((raw<=276))<<1) | (unsigned((q46<=1))<<2) | (unsigned((q44<=0))<<3) | (unsigned((q47<=14))<<4)];
    d+=f4_3[(unsigned((q46<=0))<<0) | (unsigned((raw<=111))<<1) | (unsigned((raw<=439))<<2) | (unsigned((q47<=14))<<3) | (unsigned((q44<=0))<<4)];
    d+=f4_4[(unsigned((q7<=1))<<0) | (unsigned((c<=34))<<1) | (unsigned((q47<=14))<<2) | (unsigned((raw<=439))<<3) | (unsigned((q46<=1))<<4)];
    return finish(raw,d);
  }
  case 5: {
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f5_0[(unsigned((q42<=2))<<0) | (unsigned((q42<=3))<<1) | (unsigned((raw<=33))<<2) | (unsigned((raw<=177))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_1[(unsigned((q42<=2))<<0) | (unsigned((q68<=9))<<1) | (unsigned((raw<=19))<<2) | (unsigned((c<=59))<<3) | (unsigned((c<=58))<<4)];
    d+=f5_2[(unsigned((q42<=2))<<0) | (unsigned((raw<=177))<<1) | (unsigned((q42<=4))<<2) | (unsigned((c<=57))<<3) | (unsigned((c<=55))<<4)];
    d+=f5_3[(unsigned((q42<=3))<<0) | (unsigned((raw<=149))<<1) | (unsigned((c<=47))<<2) | (unsigned((c<=43))<<3) | (unsigned((raw<=3))<<4)];
    d+=f5_4[(unsigned((q42<=2))<<0) | (unsigned((c<=43))<<1) | (unsigned((c<=47))<<2) | (unsigned((c<=57))<<3) | (unsigned((c<=58))<<4)];
    d+=f5_5[(unsigned((q42<=4))<<0) | (unsigned((raw<=27))<<1) | (unsigned((c<=59))<<2) | (unsigned((c<=58))<<3) | (unsigned((raw<=177))<<4)];
    d+=f5_6[(unsigned((q42<=2))<<0) | (unsigned((raw<=39))<<1) | (unsigned((raw<=33))<<2) | (unsigned((c<=43))<<3) | (unsigned((c<=55))<<4)];
    return finish(raw,d);
  }
  case 6: {
    const uint16_t q41=uint16_t(this->a.lh);
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q44=uint16_t(this->a.bt);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f6_0[(unsigned((q44<=3))<<0) | (unsigned((c<=70))<<1) | (unsigned((q42<=3))<<2) | (unsigned((q68<=7))<<3) | (unsigned((raw<=47))<<4)];
    d+=f6_1[(unsigned((q44<=3))<<0) | (unsigned((c<=71))<<1) | (unsigned((q42<=3))<<2) | (unsigned((q68<=7))<<3) | (unsigned((c<=89))<<4)];
    d+=f6_2[(unsigned((q41<=4))<<0) | (unsigned((c<=70))<<1) | (unsigned((raw<=10))<<2) | (unsigned((raw<=33))<<3) | (unsigned((c<=89))<<4)];
    d+=f6_3[(unsigned((q44<=3))<<0) | (unsigned((raw<=65))<<1) | (unsigned((raw<=278))<<2) | (unsigned((c<=89))<<3) | (unsigned((q68<=7))<<4)];
    return finish(raw,d);
  }
  case 7: {
    const uint16_t q13=uint16_t(this->a.qp);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f7_0[(unsigned((q68<=12))<<0) | (unsigned((c<=148))<<1) | (unsigned((c<=114))<<2) | (unsigned((raw<=16))<<3) | (unsigned((c<=117))<<4)];
    d+=f7_1[(unsigned((q68<=11))<<0) | (unsigned((c<=134))<<1) | (unsigned((raw<=92))<<2) | (unsigned((q13<=104))<<3) | (unsigned((c<=128))<<4)];
    d+=f7_2[(unsigned((q68<=12))<<0) | (unsigned((raw<=223))<<1) | (unsigned((c<=118))<<2) | (unsigned((c<=121))<<3) | (unsigned((q13<=104))<<4)];
    return finish(raw,d);
  }
  case 8: {
    const uint16_t q13=uint16_t(this->a.qp);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f8_0[(unsigned((q13<=88))<<0) | (unsigned((q68<=8))<<1) | (unsigned((raw<=132))<<2)];
    d+=f8_1[(unsigned((q13<=88))<<0)];
    return finish(raw,d);
  }
  case 9: {
    const uint16_t q10=uint16_t((uint8_t(evidence.prediction)));
    const uint16_t q13=uint16_t(this->a.qp);
    const uint16_t q41=uint16_t(this->a.lh);
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q45=uint16_t(this->a.split);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f9_0[(unsigned((q10<=3))<<0) | (unsigned((q41<=3))<<1) | (unsigned((raw<=3))<<2) | (unsigned((c<=172))<<3) | (unsigned((q45<=3))<<4)];
    d+=f9_1[(unsigned((q10<=3))<<0) | (unsigned((q10<=4))<<1) | (unsigned((c<=169))<<2) | (unsigned((raw<=13))<<3) | (unsigned((q68<=8))<<4)];
    d+=f9_2[(unsigned((q45<=3))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q47<=4))<<2) | (unsigned((q68<=8))<<3) | (unsigned((c<=171))<<4)];
    d+=f9_3[(unsigned((q68<=13))<<0) | (unsigned((q68<=11))<<1) | (unsigned((c<=171))<<2) | (unsigned((q13<=98))<<3) | (unsigned((raw<=96))<<4)];
    d+=f9_4[(unsigned((q10<=3))<<0) | (unsigned((raw<=96))<<1) | (unsigned((q10<=4))<<2) | (unsigned((q45<=3))<<3) | (unsigned((q41<=3))<<4)];
    d+=f9_5[(unsigned((q68<=13))<<0) | (unsigned((raw<=1))<<1) | (unsigned((c<=169))<<2) | (unsigned((q68<=11))<<3) | (unsigned((q13<=98))<<4)];
    d+=f9_6[(unsigned((q47<=4))<<0) | (unsigned((q42<=5))<<1) | (unsigned((raw<=247))<<2) | (unsigned((q41<=3))<<3) | (unsigned((q10<=4))<<4)];
    d+=f9_7[(unsigned((q10<=3))<<0) | (unsigned((c<=169))<<1) | (unsigned((raw<=310))<<2) | (unsigned((q68<=8))<<3) | (unsigned((q13<=98))<<4)];
    return finish(raw,d);
  }
  case 10: {
    const uint16_t q5=uint16_t((uint8_t(a.plane)));
    const uint16_t q12=uint16_t((a.mask));
    const uint16_t q47=uint16_t(this->a.legal);
    int d=0;
    d+=f10_0[(unsigned((q12<=14))<<0) | (unsigned((q5<=1))<<1) | (unsigned((q12<=10))<<2) | (unsigned((c<=761))<<3) | (unsigned((raw<=407))<<4)];
    d+=f10_1[(unsigned((q12<=14))<<0) | (unsigned((raw<=329))<<1) | (unsigned((q47<=14))<<2) | (unsigned((c<=716))<<3) | (unsigned((q5<=1))<<4)];
    d+=f10_2[(unsigned((q12<=12))<<0) | (unsigned((q5<=1))<<1) | (unsigned((raw<=178))<<2) | (unsigned((q47<=14))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_3[(unsigned((q12<=10))<<0) | (unsigned((raw<=281))<<1) | (unsigned((q47<=14))<<2) | (unsigned((q12<=12))<<3) | (unsigned((raw<=362))<<4)];
    d+=f10_4[(unsigned((q12<=10))<<0) | (unsigned((raw<=281))<<1) | (unsigned((c<=716))<<2) | (unsigned((raw<=329))<<3) | (unsigned((q12<=14))<<4)];
    return finish(raw,d);
  }
  case 11: {
    const uint16_t q41=uint16_t(this->a.lh);
    const uint16_t q69=uint16_t(clip(16+w-h));
    int d=0;
    d+=f11_0[(unsigned((q69<=15))<<0) | (unsigned((q41<=4))<<1) | (unsigned((q69<=16))<<2) | (unsigned((raw<=9))<<3) | (unsigned((q41<=3))<<4)];
    d+=f11_1[(unsigned((q69<=15))<<0) | (unsigned((q41<=4))<<1) | (unsigned((q69<=16))<<2) | (unsigned((raw<=4))<<3) | (unsigned((raw<=48))<<4)];
    d+=f11_2[(unsigned((q69<=15))<<0) | (unsigned((raw<=496))<<1) | (unsigned((q41<=4))<<2) | (unsigned((raw<=6))<<3) | (unsigned((q41<=3))<<4)];
    return finish(raw,d);
  }
  case 13: {
    const uint16_t q10=uint16_t((uint8_t(evidence.prediction)));
    const uint16_t q12=uint16_t((a.mask));
    const uint16_t q40=uint16_t(this->a.lw);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f13_0[(unsigned((q12<=10))<<0) | (unsigned((q10<=4))<<1) | (unsigned((c<=556))<<2) | (unsigned((q68<=7))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_1[(unsigned((q12<=10))<<0) | (unsigned((q10<=4))<<1) | (unsigned((q40<=4))<<2) | (unsigned((c<=556))<<3) | (unsigned((q12<=13))<<4)];
    d+=f13_2[(unsigned((q12<=10))<<0) | (unsigned((q10<=5))<<1) | (unsigned((c<=590))<<2) | (unsigned((q68<=7))<<3) | (unsigned((q10<=4))<<4)];
    d+=f13_3[(unsigned((q12<=10))<<0) | (unsigned((q40<=4))<<1) | (unsigned((q68<=7))<<2) | (unsigned((q12<=13))<<3) | (unsigned((c<=590))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((q68<=7))<<0) | (unsigned((q10<=4))<<1) | (unsigned((q12<=10))<<2) | (unsigned((c<=556))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_5[(unsigned((q40<=4))<<0) | (unsigned((c<=556))<<1) | (unsigned((q12<=13))<<2) | (unsigned((q10<=4))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_6[(unsigned((q68<=7))<<0) | (unsigned((q10<=4))<<1) | (unsigned((q10<=5))<<2) | (unsigned((q12<=13))<<3) | (unsigned((q40<=4))<<4)];
    return finish(raw,d);
  }
  case 14: {
    const uint16_t q4=uint16_t((uint8_t(a.channel)));
    const uint16_t q10=uint16_t((uint8_t(evidence.prediction)));
    const uint16_t q12=uint16_t((a.mask));
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q47=uint16_t(this->a.legal);
    int d=0;
    d+=f14_0[(unsigned((q12<=8))<<0) | (unsigned((q42<=2))<<1) | (unsigned((q4<=0))<<2) | (unsigned((raw<=301))<<3) | (unsigned((q10<=1))<<4)];
    d+=f14_1[(unsigned((q12<=8))<<0) | (unsigned((q47<=31))<<1) | (unsigned((c<=1220))<<2) | (unsigned((q10<=1))<<3) | (unsigned((q42<=2))<<4)];
    d+=f14_2[(unsigned((q12<=8))<<0) | (unsigned((q4<=0))<<1) | (unsigned((raw<=143))<<2) | (unsigned((raw<=301))<<3) | (unsigned((q47<=43))<<4)];
    d+=f14_3[(unsigned((q12<=8))<<0)];
    d+=f14_4[(unsigned((q12<=8))<<0)];
    d+=f14_5[(unsigned((q12<=8))<<0)];
    d+=f14_6[(unsigned((q12<=8))<<0) | (unsigned((q42<=2))<<1) | (unsigned((c<=1220))<<2) | (unsigned((q47<=7))<<3) | (unsigned((c<=1221))<<4)];
    d+=f14_7[(unsigned((q12<=8))<<0)];
    d+=f14_8[(unsigned((q12<=8))<<0)];
    d+=f14_9[(unsigned((q12<=8))<<0)];
    d+=f14_10[(unsigned((q12<=8))<<0)];
    d+=f14_11[(unsigned((q12<=8))<<0)];
    return finish(raw,d);
  }
  case 15: {
    const uint16_t q10=uint16_t((uint8_t(evidence.prediction)));
    const uint16_t q12=uint16_t((a.mask));
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f15_0[(unsigned((q68<=12))<<0) | (unsigned((raw<=5))<<1) | (unsigned((q68<=8))<<2) | (unsigned((q12<=9))<<3) | (unsigned((q10<=9))<<4)];
    d+=f15_1[(unsigned((q42<=2))<<0) | (unsigned((c<=1243))<<1) | (unsigned((raw<=21))<<2) | (unsigned((q68<=8))<<3) | (unsigned((q10<=9))<<4)];
    d+=f15_2[(unsigned((q47<=4))<<0) | (unsigned((c<=1238))<<1) | (unsigned((q12<=9))<<2) | (unsigned((raw<=53))<<3) | (unsigned((q68<=9))<<4)];
    d+=f15_3[(unsigned((q68<=12))<<0) | (unsigned((raw<=423))<<1) | (unsigned((c<=1254))<<2) | (unsigned((raw<=1))<<3) | (unsigned((q68<=8))<<4)];
    d+=f15_4[(unsigned((q47<=4))<<0) | (unsigned((c<=1251))<<1) | (unsigned((q68<=9))<<2) | (unsigned((raw<=8))<<3) | (unsigned((q10<=9))<<4)];
    d+=f15_5[(unsigned((q42<=2))<<0) | (unsigned((raw<=53))<<1) | (unsigned((c<=1254))<<2) | (unsigned((q10<=9))<<3) | (unsigned((q68<=8))<<4)];
    return finish(raw,d);
  }
  case 16: {
    const uint16_t q11=uint16_t((uint8_t(a.td)));
    int d=0;
    d+=f16_0[(unsigned((q11<=0))<<0) | (unsigned((raw<=156))<<1)];
    d+=f16_1[(unsigned((q11<=0))<<0)];
    return finish(raw,d);
  }
  case 17: {
    const uint16_t q4=uint16_t((uint8_t(a.channel)));
    const uint16_t q43=uint16_t(this->a.qt);
    const uint16_t q46=uint16_t(this->a.part);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f17_0[(unsigned((q4<=0))<<0) | (unsigned((raw<=39))<<1) | (unsigned((q68<=11))<<2) | (unsigned((c<=1308))<<3) | (unsigned((q68<=8))<<4)];
    d+=f17_1[(unsigned((q43<=2))<<0) | (unsigned((raw<=12))<<1) | (unsigned((c<=1309))<<2) | (unsigned((q68<=10))<<3) | (unsigned((raw<=34))<<4)];
    d+=f17_2[(unsigned((q4<=0))<<0) | (unsigned((q68<=11))<<1) | (unsigned((c<=1308))<<2) | (unsigned((q68<=6))<<3) | (unsigned((q46<=0))<<4)];
    d+=f17_3[(unsigned((q4<=0))<<0) | (unsigned((c<=1322))<<1) | (unsigned((raw<=34))<<2) | (unsigned((raw<=195))<<3) | (unsigned((q47<=27))<<4)];
    d+=f17_4[(unsigned((q43<=2))<<0) | (unsigned((q46<=0))<<1) | (unsigned((c<=1318))<<2) | (unsigned((raw<=87))<<3) | (unsigned((raw<=195))<<4)];
    d+=f17_5[(unsigned((q68<=11))<<0) | (unsigned((raw<=15))<<1) | (unsigned((c<=1308))<<2) | (unsigned((q68<=8))<<3) | (unsigned((raw<=195))<<4)];
    return finish(raw,d);
  }
  case 19: {
    const uint16_t q6=uint16_t((uint8_t(a.mode)));
    const uint16_t q13=uint16_t(this->a.qp);
    const uint16_t q41=uint16_t(this->a.lh);
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f19_0[(unsigned((q42<=1))<<0) | (unsigned((raw<=358))<<1) | (unsigned((c<=1262))<<2) | (unsigned((q68<=6))<<3) | (unsigned((raw<=217))<<4)];
    d+=f19_1[(unsigned((q42<=1))<<0) | (unsigned((raw<=358))<<1) | (unsigned((c<=1291))<<2) | (unsigned((c<=1261))<<3) | (unsigned((q68<=8))<<4)];
    d+=f19_2[(unsigned((q68<=9))<<0) | (unsigned((q6<=0))<<1) | (unsigned((q68<=7))<<2) | (unsigned((c<=1343))<<3) | (unsigned((q13<=99))<<4)];
    d+=f19_3[(unsigned((q68<=6))<<0) | (unsigned((q6<=0))<<1) | (unsigned((q68<=8))<<2) | (unsigned((raw<=60))<<3) | (unsigned((c<=1291))<<4)];
    d+=f19_4[(unsigned((q13<=106))<<0) | (unsigned((c<=1291))<<1) | (unsigned((raw<=217))<<2) | (unsigned((q68<=9))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_5[(unsigned((q41<=7))<<0) | (unsigned((c<=1261))<<1) | (unsigned((c<=1259))<<2) | (unsigned((raw<=217))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_6[(unsigned((q13<=99))<<0) | (unsigned((q41<=7))<<1) | (unsigned((c<=1291))<<2) | (unsigned((c<=1261))<<3) | (unsigned((q68<=9))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 9 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=9;
const unsigned identity=0xCF09u;
const char revision[]="E10-M1-ST1 id=09 module=A scope=-1 run=A";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={-11,0,0,0,0,0,0,0,0,0,0,0,-5,-12,0,0,-1,0,10,0,-6,0,-3,0,0,0,0,0,6,0,-2,1};
constexpr int8_t f0_1[]={-2,-10,-2,-2,0,7,-5,-1,0,0,0,1,0,0,-27,-1,-3,0,4,-5,25,-6,7,0,0,0,-3,3,0,0,-5,1};
constexpr int8_t f0_2[]={-1,16,-1,9,0,0,0,0,0,0,0,0,0,0,0,0,0,-4,1,15,0,0,0,0,1,2,-3,0,0,-5,-6,6};
constexpr int8_t f1_0[]={-3,-23,-5,-1,-7,-4,1,3,-19,0,1,16,-14,-37,-3,12,-21,0,-14,0,-3,5,1,7,-31,0,12,0,-8,1,2,1};
constexpr int8_t f1_1[]={-7,0,-1,0,0,0,0,0,-17,0,-2,4,0,0,-4,0,-5,-1,-1,2,0,0,-9,1,1,7,13,2,-4,-23,-5,7};
constexpr int8_t f1_2[]={-2,3,-8,4,21,0,8,0,11,-7,-2,-2,-66,0,3,0,13,-1,5,1,4,2,-3,3,0,-3,-7,1,-6,2,1,0};
constexpr int8_t f1_3[]={-1,0,-8,11,0,1,0,-1,4,-6,-6,8,-1,2,-6,-8,-3,1,0,0,0,-18,-5,-8,25,5,-14,-17,0,-2,7,7};
constexpr int8_t f1_4[]={0,-34,1,17,0,0,-9,0,1,39,-2,-6,0,0,-1,5,0,0,0,4,0,0,-8,-1,0,4,-2,3,-4,-4,0,3};
constexpr int8_t f1_5[]={0,0,-1,7,0,0,-1,11,-2,-4,0,0,-2,-7,0,0,-1,2,-3,1,0,-3,0,5,2,-19,0,0,0,4,0,0};
constexpr int8_t f1_6[]={2,17,-11,-3,-10,1,2,-2,2,17,-3,-1,7,6,3,7,-14,0,-2,0,19,-8,6,0,-7,0,-4,0,-14,20,17,0};
constexpr int8_t f2_0[]={-1,-14,30,0,-2,0,10,0,0,0,0,0,0,0,0,0,0,0,0,0,7,-5,4,4,0,0,0,0,0,-4,14,0};
constexpr int8_t f2_1[]={-1,0,0,0,5,0,0,0,-1,0,0,0,1,0,0,0,6,0,0,0,24,0,0,0,-1,0,-26,0,1,4,-2,3};
constexpr int8_t f2_2[]={4,0,0,0,-6,-5,0,0,-2,0,31,0,0,-9,10,0,0,0,0,0,8,15,0,0,0,0,0,0,-1,-1,3,0};
constexpr int8_t f3_0[]={-5,6,13,18,0,0,0,0,-17,-4,0,0,0,0,0,0,-3,1,-11,13,4,2,-11,-3,-2,-4,0,0,-7,5,0,0};
constexpr int8_t f3_1[]={-7,1,12,0,0,1,0,3,-2,-1,0,3,0,-7,0,23,-1,1,7,-1,0,4,1,3,-2,-1,0,0,-12,-2,0,3};
constexpr int8_t f3_2[]={0,1,10,5,0,0,-23,0,-8,16,0,10,0,0,0,-1,-2,-1,0,9,0,0,0,2,8,1,0,-1,0,0,0,-1};
constexpr int8_t f4_0[]={3,4,0,0,0,0,0,0,-3,-2,0,0,0,0,0,0,-24,-20,0,0,0,0,0,0,1,2,0,0,-11,6,0,-6};
constexpr int8_t f4_1[]={-10,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,-4,0,0,0,0,6,0,0,0,0,0,0,3,3,0,-6};
constexpr int8_t f4_2[]={0,0,0,0,-3,1,3,2,0,-13,0,0,0,-2,0,-3,0,0,0,0,0,0,-1,0,0,0,0,0,0,0,0,1};
constexpr int8_t f4_3[]={-4,0,0,0,0,0,0,0,-2,0,0,0,0,0,0,0,1,-2,0,0,0,0,0,0,-1,0,5,1,0,0,0,-3};
constexpr int8_t f5_0[]={-2,1,3,5,0,20,0,0,0,0,0,0,-2,-36,0,0,2,-3,-11,3,0,11,9,7,0,0,0,0,0,-3,0,64};
constexpr int8_t f5_1[]={-9,1,0,-14,0,0,0,0,10,0,-20,-1,0,-9,-17,7,-2,2,0,-15,0,0,0,0,1,-4,-14,-9,0,0,0,26};
constexpr int8_t f5_2[]={0,-2,0,2,0,0,0,0,0,1,0,-33,0,0,0,0,-4,2,-55,-13,-10,-5,0,-3,0,-1,0,0,0,2,0,4};
constexpr int8_t f5_3[]={7,1,-17,1,0,0,-2,0,8,-1,-11,-12,0,0,-1,1,0,-3,0,61,0,0,0,-2,0,0,0,2,0,0,0,1};
constexpr int8_t f5_4[]={0,1,0,0,0,2,0,0,-29,1,0,-4,-32,0,0,38,-7,-2,0,0,-5,6,0,0,37,1,-36,0,-7,-2,-31,0};
constexpr int8_t f5_5[]={-4,-3,0,1,4,-66,-8,-1,12,0,4,0,-14,0,-13,0,0,0,3,-3,0,0,2,0,0,0,0,-9,0,0,0,-5};
constexpr int8_t f5_6[]={-1,-1,0,0,0,0,0,1,1,2,0,0,0,0,4,1,-2,-31,3,-15,0,0,-1,35,17,-5,-21,33,0,0,10,-18};
constexpr int8_t f6_0[]={-2,-9,2,8,0,0,0,0,-5,0,11,5,5,0,-1,0,0,-8,2,-14,0,0,0,0,-9,0,18,0,6,0,-5,0};
constexpr int8_t f6_1[]={0,-1,-1,-5,4,-2,13,79,0,0,0,0,12,0,-39,0,1,1,-1,-8,3,0,-4,0,0,0,0,0,0,0,0,0};
constexpr int8_t f6_2[]={0,-2,0,0,1,-11,-4,0,0,0,0,0,0,0,0,0,0,47,0,0,3,-5,-1,0,7,0,0,0,-39,0,-33,0};
constexpr int8_t f7_0[]={-10,0,-6,11,6,0,32,-5,-3,-2,25,16,-13,-6,44,18,0,15,0,43,0,-6,0,0,0,24,0,-10,0,0,0,0};
constexpr int8_t f7_1[]={1,0,-7,3,26,-15,0,0,26,0,-42,-7,0,26,0,0,-6,-4,-5,2,-27,18,0,0,17,-1,39,7,-18,4,0,0};
constexpr int8_t f7_2[]={-1,0,0,0,0,-1,0,0,5,16,-23,-4,0,-7,0,0,0,-11,0,0,0,-2,0,0,0,0,0,24,0,14,0,1};
constexpr int8_t f7_3[]={0,-1,1,0,-6,0,-2,3,-3,-2,33,-3,0,0,4,0,-5,6,0,-17,6,-12,-1,2,0,9,0,-21,-2,0,1,-2};
constexpr int8_t f7_4[]={-1,1,0,0,0,-1,0,0,-2,0,0,0,0,1,0,0,23,-5,0,0,-1,-25,5,53,-19,-6,47,-8,-7,4,-9,7};
constexpr int8_t f7_5[]={3,7,-4,0,4,0,-6,1,-17,6,41,0,-1,-1,-32,1,0,0,-1,1,2,-7,18,13,0,11,0,-2,20,3,9,-1};
constexpr int8_t f9_0[]={-5,-1,0,0,57,32,0,58,3,0,0,0,0,0,0,0,0,-19,0,0,4,30,0,96,0,-13,0,0,-7,25,0,43};
constexpr int8_t f9_1[]={0,0,-1,0,0,0,-23,0,-9,0,2,0,0,0,23,0,6,0,7,0,0,0,-1,13,0,0,1,0,0,0,0,10};
constexpr int8_t f9_2[]={-2,0,-28,0,0,0,0,0,3,-2,3,0,0,0,0,0,39,0,35,0,0,0,16,0,-4,1,9,0,2,5,-3,24};
constexpr int8_t f9_3[]={0,-2,-5,0,49,5,-12,1,0,-11,7,0,-35,4,5,7,-1,-15,5,0,14,-25,-16,19,0,0,0,0,0,0,0,0};
constexpr int8_t f10_0[]={-2,-8,-5,-25,-1,-5,10,-12,0,0,0,-1,-1,-3,4,4,-16,15,17,-5,-3,-1,6,3,30,-17,3,-10,1,3,1,1};
constexpr int8_t f10_1[]={-2,-1,0,0,4,1,0,0,0,0,0,0,-1,0,0,0,9,-16,4,39,-5,3,1,-4,0,-3,-10,-3,-1,-5,1,-1};
constexpr int8_t f10_2[]={1,0,1,0,-2,2,-1,-14,-1,0,0,0,0,0,0,2,0,39,2,-44,-7,3,-2,-3,-2,47,-6,0,2,0,7,-10};
constexpr int8_t f10_3[]={4,19,-1,9,0,-17,-2,2,0,0,-2,0,0,0,2,0,-20,0,16,5,-51,0,-11,-45,0,0,-2,-1,0,0,0,0};
constexpr int8_t f11_0[]={-1,0,-2,0,0,0,0,0,-17,0,-17,0,31,0,-3,0,-3,1,-4,-5,0,0,0,0,6,5,58,3,-10,38,-17,-16};
constexpr int8_t f11_1[]={2,-2,-5,4,0,30,0,0,0,0,0,0,0,0,0,0,-2,9,5,11,0,-20,0,9,3,-1,-7,3,0,-6,0,1};
constexpr int8_t f13_0[]={-2,0,-1,0,-3,-19,4,0,10,3,40,0,-2,-10,0,-4,0,0,-2,0,0,0,0,-50,0,0,0,-37,0,0,-2,-2};
constexpr int8_t f13_1[]={-1,0,0,0,-1,-17,1,0,4,2,14,0,-1,-6,0,-2,0,0,-1,0,0,0,0,-40,0,0,0,-27,0,0,-1,-1};
constexpr int8_t f13_2[]={0,0,2,2,-1,-15,0,-2,0,0,0,-19,0,-34,0,-1};
constexpr int8_t f14_0[]={0,0,0,0,-2,1,-8,27,0,-10,0,-36,0,1,5,3,-6,0,0,-2,1,3,3,-1,0,2,0,-1,-1,9,1,12};
constexpr int8_t f14_1[]={0,-1,-8,0,1,0,-49,4,0,0,0,6,0,0,0,0,0,3,0,0,-14,-3,0,0,0,-7,0,0,0,2,0,0};
constexpr int8_t f15_0[]={-23,0,-3,0,0,0,0,0,-10,0,-6,0,0,0,0,0,-11,6,3,-11,0,0,0,-10,-4,21,-2,1,-1,50,-1,24};
constexpr int8_t f15_1[]={-6,-9,-14,-13,0,4,0,0,-7,6,18,10,2,-6,-1,40,1,-1,0,-4,-3,0,0,0,3,-41,0,0,3,-4,0,0};
constexpr int8_t f15_2[]={1,8,6,-5,-1,0,0,2,-4,-14,15,2,5,-7,-5,-1,-11,-5,-34,7,1,-3,4,2,-8,16,-6,-5,8,1,13,-4};
constexpr int8_t f15_3[]={0,0,6,-19,0,0,16,39,9,-1,-4,1,-26,19,2,3,0,0,-7,4,0,0,31,-4,17,-1,-1,-1,-22,1,-4,0};
constexpr int8_t f16_0[]={0,0,1,-2,-4,-12,-8,7,0,-4,-1,-3,1,-7,5,4,0,0,0,3,-4,0,-8,-5,0,0,1,-3,-13,8,-1,-1};
constexpr int8_t f16_1[]={0,0,0,0,-1,0,0,0,0,10,0,1,-2,77,-1,0,-1,0,-6,0,-4,0,4,0,1,0,-2,2,2,0,-1,-3};
constexpr int8_t f16_2[]={1,0,8,4,0,0,0,-4,0,31,0,0,0,0,0,-2,1,-2,5,-3,-14,3,-7,-1,0,0,0,0,0,55,0,-8};
constexpr int8_t f17_0[]={0,0,-2,0,-8,38,29,0,-1,-10,1,-32,-6,-35,-3,0,-1,0,9,-3,-11,12,-37,0,-5,21,-5,-2,0,11,-14,-2};
constexpr int8_t f17_1[]={0,22,-4,7,-9,-2,-1,1,0,2,0,-7,0,0,0,0,1,4,-5,-7,0,8,-5,2,0,26,0,29,0,96,0,-4};
constexpr int8_t f17_2[]={1,3,0,0,-2,-7,0,0,21,-26,0,0,-1,-6,17,0,-1,11,-2,0,3,0,0,0,5,22,0,-7,0,15,-16,-4};
constexpr int8_t f17_3[]={-31,1,15,-2,-2,-11,-5,4,40,-2,3,-2,-13,1,-4,1,0,0,0,0,15,0,1,2,0,0,0,0,10,-22,0,-3};
constexpr int8_t f17_4[]={0,-1,0,0,0,-35,0,0,-11,-18,0,0,-5,28,0,0,4,0,0,0,-5,0,0,0,-1,7,10,0,0,-24,56,0};
constexpr int8_t f17_5[]={-2,3,16,-4,43,-6,-8,26,-1,0,4,-9,-13,1,0,-17,-5,4,14,2,-17,1,-10,0,-2,0,-3,1,8,0,11,6};
constexpr int8_t f17_6[]={2,-14,0,69,-2,-8,0,-3,-22,-23,-32,0,24,1,-9,12,0,0,-2,9,0,0,1,2,0,0,7,-5,0,0,4,5};
constexpr int8_t f17_7[]={-1,0,2,0,52,1,-1,-7,0,-26,5,-15,-28,1,-13,21,0,0,-5,1,0,0,0,0,0,0,6,0,0,0,14,-32};
constexpr int8_t f17_8[]={-6,4,-15,-24,4,-2,-9,9,-22,40,2,0,-3,-17,0,-3,5,0,5,0,-1,-4,-1,-1,2,0,-4,0,5,-31,1,2};
constexpr int8_t f18_0[]={-3,-2,0,-3,9,-24,0,1,33,-20,3,-4,-1,-1,-7,14,14,0,-9,17,25,-9,6,9,0,14,0,3,9,-1,0,26};
constexpr int8_t f18_1[]={3,9,2,-5,11,3,5,7,-7,-10,-13,2,-6,2,-75,3,0,-12,11,3,0,-3,0,-1,0,-19,17,-5,18,-4,-3,16};
constexpr int8_t f18_2[]={0,0,-8,0,-9,0,11,-19,0,0,-21,0,1,1,-2,-17,0,0,-2,0,-2,0,38,0,1,0,7,-1,-6,10,2,-3};
constexpr int8_t f18_3[]={0,0,2,0,-28,12,-7,7,4,0,-10,0,-2,-20,2,2,8,0,-2,0,-11,-16,-3,8,13,0,-2,0,-10,-12,11,24};
constexpr int8_t f18_4[]={0,-9,-12,4,0,0,0,0,-5,1,19,-5,0,-5,1,-3,14,13,-7,-1,0,0,0,0,4,-12,22,0,-19,9,21,-3};
constexpr int8_t f18_5[]={6,0,0,-2,3,15,-6,-7,-11,0,4,-1,27,-3,0,7,0,-33,0,-7,0,40,0,0,1,1,5,4,4,-5,0,7};
constexpr int8_t f18_6[]={10,0};
constexpr int8_t f19_0[]={-15,-9,-3,0,-9,7,-4,2,-4,-15,9,-16,0,0,-7,0,0,16,0,-1,0,-28,0,-2,0,-7,0,-8,0,-2,0,4};
constexpr int8_t f19_1[]={-3,-6,-1,-7,1,28,2,-18,1,3,0,1,1,0,-9,0,10,13,-9,-17,-2,44,2,-29,21,-2,0,-11,-5,0,37,15};
constexpr int8_t f19_2[]={-19,9,4,-4,0,0,-4,2,-4,2,1,1,0,0,-2,0,-7,0,2,-3,0,0,-11,2,-5,5,4,-4,0,0,4,3};
constexpr int8_t f19_3[]={2,0,26,-3,-1,0,-2,0,-7,0,22,-6,6,0,-13,28,0,0,18,0,0,0,6,-1,-2,0,36,1,2,0,-6,-12};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    int d=0;
    d+=f0_0[(unsigned((q101<=200))<<0) | (unsigned((c<=6))<<1) | (unsigned((raw<=439))<<2) | (unsigned((q103<=335))<<3) | (unsigned((c<=7))<<4)];
    d+=f0_1[(unsigned((q101<=200))<<0) | (unsigned((c<=6))<<1) | (unsigned((raw<=189))<<2) | (unsigned((c<=5))<<3) | (unsigned((q102<=191))<<4)];
    d+=f0_2[(unsigned((q100<=103))<<0) | (unsigned((c<=1))<<1) | (unsigned((raw<=97))<<2) | (unsigned((raw<=149))<<3) | (unsigned((raw<=224))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q105=uint16_t(clip((int((m.getState().first))-(m.getState().second))/16+2048));
    int d=0;
    d+=f1_0[(unsigned((q105<=1940))<<0) | (unsigned((q99<=133))<<1) | (unsigned((q102<=406))<<2) | (unsigned((q96<=55))<<3) | (unsigned((raw<=332))<<4)];
    d+=f1_1[(unsigned((q105<=2074))<<0) | (unsigned((q98<=215))<<1) | (unsigned((raw<=81))<<2) | (unsigned((q96<=71))<<3) | (unsigned((q102<=192))<<4)];
    d+=f1_2[(unsigned((q103<=387))<<0) | (unsigned((q99<=159))<<1) | (unsigned((q105<=1940))<<2) | (unsigned((q98<=135))<<3) | (unsigned((q102<=406))<<4)];
    d+=f1_3[(unsigned((q105<=2074))<<0) | (unsigned((q96<=55))<<1) | (unsigned((q99<=159))<<2) | (unsigned((q98<=116))<<3) | (unsigned((raw<=131))<<4)];
    d+=f1_4[(unsigned((q102<=192))<<0) | (unsigned((c<=17))<<1) | (unsigned((raw<=200))<<2) | (unsigned((q99<=159))<<3) | (unsigned((q98<=135))<<4)];
    d+=f1_5[(unsigned((q96<=71))<<0) | (unsigned((q99<=103))<<1) | (unsigned((q98<=120))<<2) | (unsigned((raw<=81))<<3) | (unsigned((q105<=2074))<<4)];
    d+=f1_6[(unsigned((q101<=390))<<0) | (unsigned((raw<=412))<<1) | (unsigned((q96<=56))<<2) | (unsigned((q99<=119))<<3) | (unsigned((q102<=406))<<4)];
    return finish(raw,d);
  }
  case 2: {
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    int d=0;
    d+=f2_0[(unsigned((q102<=364))<<0) | (unsigned((c<=26))<<1) | (unsigned((raw<=401))<<2) | (unsigned((raw<=298))<<3) | (unsigned((raw<=362))<<4)];
    d+=f2_1[(unsigned((q103<=72))<<0) | (unsigned((q102<=199))<<1) | (unsigned((c<=26))<<2) | (unsigned((raw<=401))<<3) | (unsigned((q103<=380))<<4)];
    d+=f2_2[(unsigned((q102<=364))<<0) | (unsigned((c<=26))<<1) | (unsigned((raw<=453))<<2) | (unsigned((q103<=435))<<3) | (unsigned((raw<=401))<<4)];
    return finish(raw,d);
  }
  case 3: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q111=uint16_t(clip(512+int(q103)-r));
    int d=0;
    d+=f3_0[(unsigned((q101<=447))<<0) | (unsigned((q96<=47))<<1) | (unsigned((raw<=420))<<2) | (unsigned((c<=28))<<3) | (unsigned((raw<=462))<<4)];
    d+=f3_1[(unsigned((q101<=463))<<0) | (unsigned((raw<=413))<<1) | (unsigned((c<=28))<<2) | (unsigned((q111<=510))<<3) | (unsigned((q96<=55))<<4)];
    d+=f3_2[(unsigned((q101<=447))<<0) | (unsigned((raw<=376))<<1) | (unsigned((raw<=354))<<2) | (unsigned((q96<=47))<<3) | (unsigned((q111<=510))<<4)];
    return finish(raw,d);
  }
  case 4: {
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    int d=0;
    d+=f4_0[(unsigned((q102<=307))<<0) | (unsigned((raw<=111))<<1) | (unsigned((raw<=206))<<2) | (unsigned((c<=34))<<3) | (unsigned((raw<=307))<<4)];
    d+=f4_1[(unsigned((q103<=194))<<0) | (unsigned((raw<=91))<<1) | (unsigned((raw<=439))<<2) | (unsigned((raw<=206))<<3) | (unsigned((c<=34))<<4)];
    d+=f4_2[(unsigned((q102<=307))<<0) | (unsigned((raw<=283))<<1) | (unsigned((raw<=312))<<2) | (unsigned((q100<=251))<<3) | (unsigned((raw<=238))<<4)];
    d+=f4_3[(unsigned((q102<=307))<<0) | (unsigned((q103<=194))<<1) | (unsigned((raw<=111))<<2) | (unsigned((c<=34))<<3) | (unsigned((raw<=439))<<4)];
    return finish(raw,d);
  }
  case 5: {
    const uint16_t q97=uint16_t((m.getAdaptRateWeight()));
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q107=uint16_t(clip((int((m.getStateUsed().second))-(m.getState().second))/8+4096));
    const uint16_t q111=uint16_t(clip(512+int(q103)-r));
    int d=0;
    d+=f5_0[(unsigned((q111<=524))<<0) | (unsigned((c<=51))<<1) | (unsigned((raw<=33))<<2) | (unsigned((raw<=3))<<3) | (unsigned((q98<=116))<<4)];
    d+=f5_1[(unsigned((q98<=211))<<0) | (unsigned((q102<=22))<<1) | (unsigned((raw<=19))<<2) | (unsigned((raw<=124))<<3) | (unsigned((q107<=4033))<<4)];
    d+=f5_2[(unsigned((q103<=346))<<0) | (unsigned((q111<=433))<<1) | (unsigned((c<=43))<<2) | (unsigned((q103<=95))<<3) | (unsigned((q98<=211))<<4)];
    d+=f5_3[(unsigned((q103<=346))<<0) | (unsigned((c<=59))<<1) | (unsigned((c<=58))<<2) | (unsigned((q111<=524))<<3) | (unsigned((q103<=95))<<4)];
    d+=f5_4[(unsigned((q97<=28))<<0) | (unsigned((raw<=10))<<1) | (unsigned((q107<=4049))<<2) | (unsigned((q100<=224))<<3) | (unsigned((c<=57))<<4)];
    d+=f5_5[(unsigned((q111<=433))<<0) | (unsigned((q103<=346))<<1) | (unsigned((c<=51))<<2) | (unsigned((q100<=224))<<3) | (unsigned((q103<=247))<<4)];
    d+=f5_6[(unsigned((q101<=49))<<0) | (unsigned((c<=58))<<1) | (unsigned((c<=57))<<2) | (unsigned((raw<=39))<<3) | (unsigned((q97<=14))<<4)];
    return finish(raw,d);
  }
  case 6: {
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q106=uint16_t(clip((int((m.getStateUsed().first))-(m.getState().first))/8+4096));
    const uint16_t q107=uint16_t(clip((int((m.getStateUsed().second))-(m.getState().second))/8+4096));
    const uint16_t q110=uint16_t(clip(512+int(q102)-r));
    int d=0;
    d+=f6_0[(unsigned((q107<=3839))<<0) | (unsigned((q110<=495))<<1) | (unsigned((raw<=47))<<2) | (unsigned((raw<=65))<<3) | (unsigned((c<=86))<<4)];
    d+=f6_1[(unsigned((q106<=4062))<<0) | (unsigned((c<=71))<<1) | (unsigned((raw<=33))<<2) | (unsigned((raw<=10))<<3) | (unsigned((q110<=495))<<4)];
    d+=f6_2[(unsigned((q107<=3839))<<0) | (unsigned((c<=70))<<1) | (unsigned((c<=79))<<2) | (unsigned((raw<=10))<<3) | (unsigned((q100<=30))<<4)];
    return finish(raw,d);
  }
  case 7: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q106=uint16_t(clip((int((m.getStateUsed().first))-(m.getState().first))/8+4096));
    int d=0;
    d+=f7_0[(unsigned((q101<=251))<<0) | (unsigned((c<=114))<<1) | (unsigned((q106<=3934))<<2) | (unsigned((q99<=127))<<3) | (unsigned((raw<=16))<<4)];
    d+=f7_1[(unsigned((q102<=436))<<0) | (unsigned((q99<=114))<<1) | (unsigned((c<=114))<<2) | (unsigned((q101<=251))<<3) | (unsigned((q98<=131))<<4)];
    d+=f7_2[(unsigned((q103<=432))<<0) | (unsigned((c<=121))<<1) | (unsigned((raw<=201))<<2) | (unsigned((c<=124))<<3) | (unsigned((q100<=77))<<4)];
    d+=f7_3[(unsigned((q106<=3934))<<0) | (unsigned((c<=148))<<1) | (unsigned((q98<=131))<<2) | (unsigned((q96<=54))<<3) | (unsigned((raw<=321))<<4)];
    d+=f7_4[(unsigned((q99<=127))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=124))<<2) | (unsigned((q98<=117))<<3) | (unsigned((raw<=42))<<4)];
    d+=f7_5[(unsigned((q100<=422))<<0) | (unsigned((c<=149))<<1) | (unsigned((q98<=117))<<2) | (unsigned((raw<=321))<<3) | (unsigned((q99<=115))<<4)];
    return finish(raw,d);
  }
  case 9: {
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q106=uint16_t(clip((int((m.getStateUsed().first))-(m.getState().first))/8+4096));
    int d=0;
    d+=f9_0[(unsigned((q103<=7))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q101<=9))<<2) | (unsigned((q99<=116))<<3) | (unsigned((q98<=117))<<4)];
    d+=f9_1[(unsigned((q101<=9))<<0) | (unsigned((raw<=491))<<1) | (unsigned((raw<=403))<<2) | (unsigned((q98<=117))<<3) | (unsigned((q102<=468))<<4)];
    d+=f9_2[(unsigned((q101<=29))<<0) | (unsigned((q106<=3996))<<1) | (unsigned((c<=171))<<2) | (unsigned((raw<=310))<<3) | (unsigned((c<=172))<<4)];
    d+=f9_3[(unsigned((q103<=7))<<0) | (unsigned((raw<=13))<<1) | (unsigned((q101<=9))<<2) | (unsigned((q99<=116))<<3) | (unsigned((c<=171))<<4)];
    return finish(raw,d);
  }
  case 10: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    int d=0;
    d+=f10_0[(unsigned((q96<=54))<<0) | (unsigned((raw<=178))<<1) | (unsigned((c<=761))<<2) | (unsigned((q99<=227))<<3) | (unsigned((q102<=129))<<4)];
    d+=f10_1[(unsigned((q96<=54))<<0) | (unsigned((q102<=272))<<1) | (unsigned((raw<=329))<<2) | (unsigned((c<=761))<<3) | (unsigned((q102<=333))<<4)];
    d+=f10_2[(unsigned((q102<=129))<<0) | (unsigned((c<=716))<<1) | (unsigned((raw<=281))<<2) | (unsigned((q99<=227))<<3) | (unsigned((q96<=54))<<4)];
    d+=f10_3[(unsigned((q103<=344))<<0) | (unsigned((raw<=407))<<1) | (unsigned((q99<=227))<<2) | (unsigned((raw<=362))<<3) | (unsigned((q102<=333))<<4)];
    return finish(raw,d);
  }
  case 11: {
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q107=uint16_t(clip((int((m.getStateUsed().second))-(m.getState().second))/8+4096));
    const uint16_t q110=uint16_t(clip(512+int(q102)-r));
    int d=0;
    d+=f11_0[(unsigned((q100<=3))<<0) | (unsigned((q107<=4085))<<1) | (unsigned((raw<=6))<<2) | (unsigned((raw<=9))<<3) | (unsigned((q110<=512))<<4)];
    d+=f11_1[(unsigned((q103<=226))<<0) | (unsigned((q110<=512))<<1) | (unsigned((q101<=35))<<2) | (unsigned((q107<=4085))<<3) | (unsigned((q107<=4097))<<4)];
    return finish(raw,d);
  }
  case 13: {
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    int d=0;
    d+=f13_0[(unsigned((q103<=52))<<0) | (unsigned((c<=590))<<1) | (unsigned((q100<=137))<<2) | (unsigned((q101<=96))<<3) | (unsigned((c<=556))<<4)];
    d+=f13_1[(unsigned((q103<=52))<<0) | (unsigned((c<=590))<<1) | (unsigned((q100<=137))<<2) | (unsigned((q101<=96))<<3) | (unsigned((c<=556))<<4)];
    d+=f13_2[(unsigned((q103<=52))<<0) | (unsigned((q101<=96))<<1) | (unsigned((q100<=137))<<2) | (unsigned((c<=590))<<3)];
    return finish(raw,d);
  }
  case 14: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    int d=0;
    d+=f14_0[(unsigned((q98<=116))<<0) | (unsigned((raw<=301))<<1) | (unsigned((c<=1221))<<2) | (unsigned((q96<=65))<<3) | (unsigned((q101<=327))<<4)];
    d+=f14_1[(unsigned((q101<=373))<<0) | (unsigned((c<=1220))<<1) | (unsigned((q96<=65))<<2) | (unsigned((q103<=197))<<3) | (unsigned((q98<=108))<<4)];
    return finish(raw,d);
  }
  case 15: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q105=uint16_t(clip((int((m.getState().first))-(m.getState().second))/16+2048));
    const uint16_t q107=uint16_t(clip((int((m.getStateUsed().second))-(m.getState().second))/8+4096));
    int d=0;
    d+=f15_0[(unsigned((q102<=6))<<0) | (unsigned((q99<=241))<<1) | (unsigned((raw<=5))<<2) | (unsigned((c<=1243))<<3) | (unsigned((q105<=2246))<<4)];
    d+=f15_1[(unsigned((q105<=2041))<<0) | (unsigned((raw<=1))<<1) | (unsigned((q99<=131))<<2) | (unsigned((c<=1238))<<3) | (unsigned((q107<=4089))<<4)];
    d+=f15_2[(unsigned((q102<=229))<<0) | (unsigned((q105<=2041))<<1) | (unsigned((c<=1244))<<2) | (unsigned((q107<=4089))<<3) | (unsigned((q96<=55))<<4)];
    d+=f15_3[(unsigned((q105<=2246))<<0) | (unsigned((c<=1251))<<1) | (unsigned((q107<=4089))<<2) | (unsigned((q99<=241))<<3) | (unsigned((q101<=280))<<4)];
    return finish(raw,d);
  }
  case 16: {
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q111=uint16_t(clip(512+int(q103)-r));
    int d=0;
    d+=f16_0[(unsigned((q99<=98))<<0) | (unsigned((q100<=229))<<1) | (unsigned((q111<=494))<<2) | (unsigned((q98<=100))<<3) | (unsigned((raw<=156))<<4)];
    d+=f16_1[(unsigned((q102<=95))<<0) | (unsigned((raw<=156))<<1) | (unsigned((q99<=98))<<2) | (unsigned((q100<=229))<<3) | (unsigned((q111<=494))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f16_2[(unsigned((q100<=229))<<0) | (unsigned((q99<=98))<<1) | (unsigned((raw<=156))<<2) | (unsigned((q102<=95))<<3) | (unsigned((q111<=494))<<4)];
    return finish(raw,d);
  }
  case 17: {
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q105=uint16_t(clip((int((m.getState().first))-(m.getState().second))/16+2048));
    const uint16_t q106=uint16_t(clip((int((m.getStateUsed().first))-(m.getState().first))/8+4096));
    const uint16_t q107=uint16_t(clip((int((m.getStateUsed().second))-(m.getState().second))/8+4096));
    const uint16_t q108=uint16_t(clip(512+int(q100)-r));
    const uint16_t q110=uint16_t(clip(512+int(q102)-r));
    const uint16_t q111=uint16_t(clip(512+int(q103)-r));
    int d=0;
    d+=f17_0[(unsigned((q100<=28))<<0) | (unsigned((q107<=4078))<<1) | (unsigned((q106<=4040))<<2) | (unsigned((q105<=2057))<<3) | (unsigned((raw<=87))<<4)];
    d+=f17_1[(unsigned((q100<=28))<<0) | (unsigned((c<=1309))<<1) | (unsigned((q99<=112))<<2) | (unsigned((raw<=12))<<3) | (unsigned((q110<=510))<<4)];
    d+=f17_2[(unsigned((q111<=466))<<0) | (unsigned((q108<=448))<<1) | (unsigned((c<=1322))<<2) | (unsigned((raw<=195))<<3) | (unsigned((q110<=510))<<4)];
    d+=f17_3[(unsigned((q111<=550))<<0) | (unsigned((raw<=195))<<1) | (unsigned((q99<=233))<<2) | (unsigned((q106<=4040))<<3) | (unsigned((q99<=130))<<4)];
    d+=f17_4[(unsigned((q108<=448))<<0) | (unsigned((raw<=15))<<1) | (unsigned((q99<=112))<<2) | (unsigned((q100<=60))<<3) | (unsigned((raw<=87))<<4)];
    d+=f17_5[(unsigned((q102<=311))<<0) | (unsigned((q107<=3930))<<1) | (unsigned((q103<=160))<<2) | (unsigned((c<=1318))<<3) | (unsigned((q99<=130))<<4)];
    d+=f17_6[(unsigned((q100<=28))<<0) | (unsigned((q99<=233))<<1) | (unsigned((q110<=510))<<2) | (unsigned((raw<=34))<<3) | (unsigned((q99<=130))<<4)];
    d+=f17_7[(unsigned((q111<=550))<<0) | (unsigned((q99<=250))<<1) | (unsigned((q108<=448))<<2) | (unsigned((q100<=60))<<3) | (unsigned((raw<=87))<<4)];
    d+=f17_8[(unsigned((q106<=4040))<<0) | (unsigned((q105<=2057))<<1) | (unsigned((c<=1322))<<2) | (unsigned((q110<=510))<<3) | (unsigned((q99<=130))<<4)];
    return finish(raw,d);
  }
  case 18: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q97=uint16_t((m.getAdaptRateWeight()));
    const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q105=uint16_t(clip((int((m.getState().first))-(m.getState().second))/16+2048));
    const uint16_t q106=uint16_t(clip((int((m.getStateUsed().first))-(m.getState().first))/8+4096));
    const uint16_t q107=uint16_t(clip((int((m.getStateUsed().second))-(m.getState().second))/8+4096));
    const uint16_t q110=uint16_t(clip(512+int(q102)-r));
    const uint16_t q111=uint16_t(clip(512+int(q103)-r));
    int d=0;
    d+=f18_0[(unsigned((q106<=4222))<<0) | (unsigned((q111<=420))<<1) | (unsigned((q97<=21))<<2) | (unsigned((c<=1217))<<3) | (unsigned((q99<=197))<<4)];
    d+=f18_1[(unsigned((q101<=498))<<0) | (unsigned((q107<=4096))<<1) | (unsigned((q99<=148))<<2) | (unsigned((q97<=21))<<3) | (unsigned((q98<=115))<<4)];
    d+=f18_2[(unsigned((q106<=3638))<<0) | (unsigned((q101<=416))<<1) | (unsigned((c<=1352))<<2) | (unsigned((q96<=56))<<3) | (unsigned((q99<=197))<<4)];
    d+=f18_3[(unsigned((q110<=479))<<0) | (unsigned((q96<=55))<<1) | (unsigned((q110<=510))<<2) | (unsigned((q107<=4096))<<3) | (unsigned((q99<=117))<<4)];
    d+=f18_4[(unsigned((q99<=236))<<0) | (unsigned((q98<=133))<<1) | (unsigned((q107<=4095))<<2) | (unsigned((q107<=4345))<<3) | (unsigned((q96<=38))<<4)];
    d+=f18_5[(unsigned((q106<=4222))<<0) | (unsigned((q110<=493))<<1) | (unsigned((q99<=117))<<2) | (unsigned((c<=1352))<<3) | (unsigned((q103<=130))<<4)];
    d+=f18_6[(unsigned((q105<=2884))<<0)];
    return finish(raw,d);
  }
  case 19: {
    const uint16_t q96=uint16_t((m.getWinSizes()));
    const uint16_t q97=uint16_t((m.getAdaptRateWeight()));
    const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
    const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
    const uint16_t q102=uint16_t((m.getState().first)>>6);
    const uint16_t q103=uint16_t((m.getState().second)>>6);
    const uint16_t q110=uint16_t(clip(512+int(q102)-r));
    const uint16_t q111=uint16_t(clip(512+int(q103)-r));
    int d=0;
    d+=f19_0[(unsigned((q102<=360))<<0) | (unsigned((q99<=196))<<1) | (unsigned((q97<=14))<<2) | (unsigned((c<=1291))<<3) | (unsigned((raw<=164))<<4)];
    d+=f19_1[(unsigned((q111<=447))<<0) | (unsigned((q96<=54))<<1) | (unsigned((q102<=185))<<2) | (unsigned((q99<=114))<<3) | (unsigned((q101<=96))<<4)];
    d+=f19_2[(unsigned((q99<=117))<<0) | (unsigned((raw<=358))<<1) | (unsigned((raw<=217))<<2) | (unsigned((q110<=541))<<3) | (unsigned((q96<=39))<<4)];
    d+=f19_3[(unsigned((q96<=38))<<0) | (unsigned((q96<=39))<<1) | (unsigned((q99<=117))<<2) | (unsigned((q101<=96))<<3) | (unsigned((q110<=541))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 10 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=10;
const unsigned identity=0xCF0Au;
const char revision[]="E10-M1-ST1 id=10 module=K scope=-1 run=K";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f10_0[]={15,-3,18,-5,6,-22,10,8,5,-5,12,-3,7,-9,5,-3,37,15,11,-16,-29,-9,9,-1,23,-3,12,1,5,-13,9,-4};
constexpr int8_t f10_1[]={4,-9,24,3,15,-1,8,-2,-22,-21,45,12,6,-2,19,-12,4,-9,-6,3,8,-3,10,0,20,1,40,-15,-12,1,-7,0};
constexpr int8_t f10_2[]={6,0,42,-19,25,-10,18,-27,9,0,0,0,3,0,0,0,-1,-1,28,16,22,1,25,-47,11,10,0,0,-1,-3,0,0};
constexpr int8_t f10_3[]={38,3,2,-1,0,20,-2,-2,0,-5,47,1,0,5,-28,0,0,0,3,-3,0,0,23,2,0,0,23,5,0,0,-5,-11};
constexpr int8_t f10_4[]={-96,4,37,0,4,5,-21,-6,-2,-4,-21,15,2,-1,1,-2,-14,-8,50,-24,5,-2,-20,-12,-5,10,8,-9,3,0,-4,2};
constexpr int8_t f10_5[]={19,-2,5,2,0,0,0,0,14,0,-2,-2,16,-6,-7,0,18,-5,-1,-1,-3,-2,-1,4,40,0,13,1,-10,3,-15,-3};
constexpr int8_t f10_6[]={10,-5,0,2,-22,8,-5,-1,-8,3,5,0,36,-19,3,4,12,0,4,0,4,8,-4,-8,28,-1,-4,0,0,6,8,2};
constexpr int8_t f10_7[]={-5,-31,2,37,0,-11,-4,0,-14,0,3,2,28,0,11,-9,0,-53,0,17,1,-28,0,-6,-1,0,0,-23,10,0,0,-24};
constexpr int8_t f10_8[]={-39,0,-15,0,19,-1,2,9,8,0,9,0,1,-2,-7,1,9,0,53,0,28,2,-2,-2,-34,0,1,0,4,0,-4,0};
constexpr int8_t f10_9[]={14,-5,-79,10,-25,-10,1,0,7,-1,-11,-2,29,-13,1,0,0,25,0,-27,0,10,0,-2,0,3,0,8,0,-5,0,0};
constexpr int8_t f10_10[]={-35,-3,14,-9,10,8,1,0,-40,13,-18,8,43,15,17,-5,15,-2,29,5,10,8,1,-1,0,10,-23,18,11,15,1,-1};
constexpr int8_t f10_11[]={18,4,33,3,-15,21,-15,-2,0,4,-24,4,-6,6,-5,5,14,18,-6,-77,1,29,-10,-3,-1,-1,1,-76,0,5,-3,1};
constexpr int8_t f11_0[]={-9,25,-21,6,-20,73,-22,10,-22,12,-24,-3,-6,44,-30,7,0,0,0,0,36,45,13,4,0,0,0,0,-17,2,-26,17};
constexpr int8_t f11_1[]={-2,33,-5,15,-15,19,-1,22,-5,19,-11,-11,-26,-8,-4,-9,-13,12,6,20,-27,14,6,5,20,22,21,22,1,18,2,21};
constexpr int8_t f11_2[]={-9,-1,51,-1,-1,-2,-31,-9,-10,5,0,0,3,7,32,48,-11,15,-5,-6,3,3,-4,-4,18,3,0,-1,-13,3,-2,46};
constexpr int8_t f11_3[]={-1,0,-32,3,-8,0,-6,-2,47,0,-21,-18,4,0,0,8,-5,0,-16,-1,-7,0,-14,9,2,0,-43,-1,-5,0,37,-2};
constexpr int8_t f11_4[]={-1,11,0,0,-1,-12,0,0,1,-8,-26,-23,-2,-3,6,-7,25,-8,0,0,-7,-34,0,0,0,-3,22,-19,9,23,6,12};
constexpr int8_t f11_5[]={-19,-27,0,4,0,0,0,0,3,-15,-5,0,0,0,0,0,0,0,-16,3,0,0,10,-13,0,0,16,0,0,0,6,16};
constexpr int8_t f13_0[]={10,-9,-3,-16,36,17,2,-3,0,0,0,0,5,-6,-4,-13,0,0,0,0,0,0,0,0,0,0,0,0,13,-1,3,-2};
constexpr int8_t f13_1[]={0,0,51,4,0,0,0,20,-10,6,-10,-5,-6,3,-9,-3,0,0,0,18,0,0,0,14,9,9,-1,-5,-10,2,-5,1};
constexpr int8_t f13_2[]={8,-4,3,3,-1,-7,-2,7,0,0,0,0,10,0,-2,-10,-3,-2,-1,0,1,-4,-8,1,0,0,0,0,-2,-13,6,11};
constexpr int8_t f13_3[]={6,18,-7,-2,-2,-4,-1,-1,0,-3,-3,2,-11,-2,-4,-16,3,5,1,-5,-2,0,-9,-2,2,9,-6,14,-2,2,-8,3};
constexpr int8_t f13_4[]={0,7,-4,7,-20,-3,-29,-2,-15,1,3,-10,-7,-9,-1,0,-27,10,51,16,0,-8,0,3,5,1,-10,13,0,1,0,-1};
constexpr int8_t f13_5[]={-8,5,0,4,3,2,-9,0,-26,-2,2,13,1,-1,0,0,1,1,21,7,-13,-2,-3,-2,-9,-5,0,6,-11,3,-6,-1};
constexpr int8_t f13_6[]={0,-27,8,0,-1,6,4,0,-3,10,-24,-2,3,0,13,-3,-3,15,-28,0,-2,4,-7,0,-4,4,-2,2,1,-2,26,-2};
constexpr int8_t f13_7[]={-1,-2,9,0,11,-4,-18,-2,0,0,-4,0,0,0,1,1,1,-4,-5,0,4,1,-2,0,0,0,2,0,0,0,-1,0};
constexpr int8_t f16_0[]={-4,1,-1,1,-1,2,-1,3};
constexpr int8_t f16_1[]={-1,1,0,0,-1,1,-1,1};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((g==10||g==11||g==13||g==16))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 10: {
    const uint16_t q147=uint16_t((uint8_t(evidence.hx)));
    const uint16_t q149=uint16_t((uint8_t(evidence.mx)));
    const uint16_t q153=uint16_t(clip(u+v));
    const uint16_t q173=uint16_t(clip(128+int((uint8_t(evidence.hx)))-(uint8_t(evidence.hy))));
    const uint16_t q174=uint16_t(clip((uint8_t(evidence.axis))==1?(uint8_t(evidence.mx))-(uint8_t(evidence.hx)):(uint8_t(evidence.my))-(uint8_t(evidence.hy))));
    const uint16_t q175=uint16_t(clip(int((uint8_t(evidence.hx)))+(uint8_t(evidence.hy))));
    int d=0;
    d+=f10_0[(unsigned((q153<=8))<<0) | (unsigned((q175<=2))<<1) | (unsigned((q149<=4))<<2) | (unsigned((raw<=407))<<3) | (unsigned((q147<=0))<<4)];
    d+=f10_1[(unsigned((q153<=10))<<0) | (unsigned((q175<=2))<<1) | (unsigned((c<=761))<<2) | (unsigned((q174<=1))<<3) | (unsigned((raw<=329))<<4)];
    d+=f10_2[(unsigned((q153<=13))<<0) | (unsigned((q173<=123))<<1) | (unsigned((q149<=4))<<2) | (unsigned((q175<=3))<<3) | (unsigned((q174<=1))<<4)];
    d+=f10_3[(unsigned((q175<=7))<<0) | (unsigned((q174<=8))<<1) | (unsigned((q149<=4))<<2) | (unsigned((q147<=1))<<3) | (unsigned((q174<=1))<<4)];
    d+=f10_4[(unsigned((q153<=8))<<0) | (unsigned((q174<=1))<<1) | (unsigned((q147<=5))<<2) | (unsigned((raw<=407))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_5[(unsigned((q153<=13))<<0) | (unsigned((raw<=407))<<1) | (unsigned((c<=716))<<2) | (unsigned((q174<=4))<<3) | (unsigned((q147<=1))<<4)];
    d+=f10_6[(unsigned((q175<=7))<<0) | (unsigned((q174<=4))<<1) | (unsigned((raw<=178))<<2) | (unsigned((c<=761))<<3) | (unsigned((q153<=8))<<4)];
    d+=f10_7[(unsigned((q173<=123))<<0) | (unsigned((q174<=4))<<1) | (unsigned((raw<=281))<<2) | (unsigned((q149<=4))<<3) | (unsigned((q175<=5))<<4)];
    d+=f10_8[(unsigned((q174<=7))<<0) | (unsigned((q147<=1))<<1) | (unsigned((q174<=10))<<2) | (unsigned((q153<=10))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_9[(unsigned((q174<=6))<<0) | (unsigned((q147<=5))<<1) | (unsigned((q175<=7))<<2) | (unsigned((raw<=362))<<3) | (unsigned((q174<=1))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f10_10[(unsigned((q174<=6))<<0) | (unsigned((q153<=13))<<1) | (unsigned((q147<=5))<<2) | (unsigned((raw<=178))<<3) | (unsigned((c<=761))<<4)];
    d+=f10_11[(unsigned((q174<=1))<<0) | (unsigned((q149<=4))<<1) | (unsigned((raw<=329))<<2) | (unsigned((q153<=10))<<3) | (unsigned((q175<=5))<<4)];
    return finish(raw,d);
  }
  case 11: {
    const uint16_t q136=uint16_t((a.sub));
    const uint16_t q138=uint16_t((a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0));
    const uint16_t q142=uint16_t((spectra[1]));
    const uint16_t q143=uint16_t((spectra[2]));
    const uint16_t q147=uint16_t((uint8_t(evidence.hx)));
    const uint16_t q148=uint16_t((uint8_t(evidence.hy)));
    const uint16_t q150=uint16_t((uint8_t(evidence.my)));
    int d=0;
    d+=f11_0[(unsigned((q136<=3))<<0) | (unsigned((q143<=1))<<1) | (unsigned((raw<=48))<<2) | (unsigned((q142<=2))<<3) | (unsigned((raw<=9))<<4)];
    d+=f11_1[(unsigned((q138<=64))<<0) | (unsigned((q142<=2))<<1) | (unsigned((q143<=0))<<2) | (unsigned((q150<=6))<<3) | (unsigned((q147<=3))<<4)];
    d+=f11_2[(unsigned((q136<=3))<<0) | (unsigned((raw<=4))<<1) | (unsigned((q147<=7))<<2) | (unsigned((q138<=125))<<3) | (unsigned((q142<=2))<<4)];
    d+=f11_3[(unsigned((q136<=10))<<0) | (unsigned((q136<=13))<<1) | (unsigned((q147<=7))<<2) | (unsigned((q150<=6))<<3) | (unsigned((q148<=3))<<4)];
    d+=f11_4[(unsigned((q143<=1))<<0) | (unsigned((q150<=4))<<1) | (unsigned((q147<=3))<<2) | (unsigned((q142<=14))<<3) | (unsigned((q138<=125))<<4)];
    d+=f11_5[(unsigned((q150<=8))<<0) | (unsigned((raw<=496))<<1) | (unsigned((raw<=9))<<2) | (unsigned((q136<=6))<<3) | (unsigned((raw<=48))<<4)];
    return finish(raw,d);
  }
  case 13: {
    const uint16_t q132=uint16_t((uint8_t(std::min(255u,unsigned(a.step)))));
    const uint16_t q133=uint16_t((uint8_t(std::min(255u,unsigned(a.nz)))));
    const uint16_t q137=uint16_t((a.ptr));
    const uint16_t q140=uint16_t((uint8_t(a.y)));
    const uint16_t q154=uint16_t(clip(std::min(x,y)));
    const uint16_t q158=uint16_t(clip(N-s));
    const uint16_t q160=uint16_t(clip(mass-occ));
    const uint16_t q167=uint16_t(clip(std::abs((x-1)*(v-1)-(y-1)*(u-1))));
    int d=0;
    d+=f13_0[(unsigned((q133<=6))<<0) | (unsigned((64*occ<50u*unsigned(mass+1)))<<1) | (unsigned((q140<=4))<<2) | (unsigned((q137<=6))<<3) | (unsigned((q137<=3))<<4)];
    d+=f13_1[(unsigned((64*(x*x+y*y)<int64_t(43)*(int64_t(u)*u+int64_t(v)*v+1)))<<0) | (unsigned((64*occ<44u*unsigned(mass+1)))<<1) | (unsigned((q154<=1))<<2) | (unsigned((q160<=11))<<3) | (unsigned((q167<=3))<<4)];
    d+=f13_2[(unsigned((q158<=9))<<0) | (unsigned((c<=556))<<1) | (unsigned((64*occ<36u*unsigned(mass+1)))<<2) | (unsigned((64*occ<18u*unsigned(mass+1)))<<3) | (unsigned((q132<=1))<<4)];
    d+=f13_3[(unsigned((q167<=3))<<0) | (unsigned((q133<=4))<<1) | (unsigned((q137<=6))<<2) | (unsigned((c<=556))<<3) | (unsigned((q154<=1))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((64*s<35u*unsigned(N+1)))<<0) | (unsigned((q154<=1))<<1) | (unsigned((q137<=6))<<2) | (unsigned((64*occ<44u*unsigned(mass+1)))<<3) | (unsigned((64*(x*x+y*y)<int64_t(24)*(int64_t(u)*u+int64_t(v)*v+1)))<<4)];
    d+=f13_5[(unsigned((64*s<35u*unsigned(N+1)))<<0) | (unsigned((q167<=3))<<1) | (unsigned((q137<=6))<<2) | (unsigned((64*occ<36u*unsigned(mass+1)))<<3) | (unsigned((c<=556))<<4)];
    d+=f13_6[(unsigned((q137<=2))<<0) | (unsigned((q132<=1))<<1) | (unsigned((c<=556))<<2) | (unsigned((q167<=3))<<3) | (unsigned((64*occ<36u*unsigned(mass+1)))<<4)];
    d+=f13_7[(unsigned((q158<=9))<<0) | (unsigned((q137<=3))<<1) | (unsigned((q167<=3))<<2) | (unsigned((q137<=2))<<3) | (unsigned((c<=590))<<4)];
    return finish(raw,d);
  }
  case 16: {
    const uint16_t q160=uint16_t(clip(mass-occ));
    const uint16_t q162=uint16_t(clip(128+mass-3*occ));
    int d=0;
    d+=f16_0[(unsigned((q162<=122))<<0) | (unsigned((q160<=1))<<1) | (unsigned((raw<=156))<<2)];
    d+=f16_1[(unsigned((q162<=122))<<0) | (unsigned((q160<=1))<<1) | (unsigned((raw<=156))<<2)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 11 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=11;
const unsigned identity=0xCF0Bu;
const char revision[]="E10-M1-ST1 id=11 module=G scope=-1 run=G";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={-19,-34,0,0,0,-12,-1,-20,-4,-32,0,0,-1,-9,2,1,0,0,0,0,1,-15,10,-6,22,25,0,0,-2,-6,3,-1};
constexpr int8_t f0_1[]={-1,-6,0,-11,-1,-4,3,0,2,1,15,8,-1,1,1,-2,0,0,-20,-5,0,0,-19,-1,0,0,4,5,0,0,5,6};
constexpr int8_t f0_2[]={-28,0,-1,0,23,0,-19,0,0,0,0,0,-12,-23,-1,-1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,-1};
constexpr int8_t f0_3[]={-10,0,-3,-1,-18,0,-2,-9,0,0,0,0,25,-16,8,-1,9,-2,-9,0,-16,2,6,-1,0,0,0,0,1,2,-4,0};
constexpr int8_t f0_4[]={-1,0,-11,0,1,0,7,0,9,0,-34,0,-11,0,-5,0,1,0,-9,0,0,0,-3,0,-1,-1,4,1,1,-3,1,7};
constexpr int8_t f1_0[]={0,0,4,0,4,0,-9,0,0,0,-8,0,0,0,-19,0,-2,4,-13,-7,2,5,2,-3,0,0,-8,-9,0,0,15,17};
constexpr int8_t f1_1[]={-3,4,3,12,9,-5,-3,1,0,0,-1,-25,0,0,3,-8,-1,0,4,12,-5,-11,-1,1,0,0,-8,0,0,0,1,3};
constexpr int8_t f1_2[]={-35,34,-3,-31,-5,-12,-2,0,8,3,-6,10,0,-2,0,16,0,0,-12,-11,0,0,5,-1,0,0,-2,-4,0,0,0,1};
constexpr int8_t f2_0[]={-2,0,0,30,1,0,-3,5,0,0,0,0,13,-11,-6,-1,-2,-1,0,35,-20,-3,0,8,0,0,0,0,-43,8,-5,2};
constexpr int8_t f2_1[]={-1,8,0,30,12,3,3,28,0,0,0,0,-13,1,-3,2,1,-1,-17,21,1,-1,21,6,0,0,0,0,-5,-3,-2,1};
constexpr int8_t f2_2[]={-4,9,0,-1,0,0,0,0,15,21,4,13,0,0,0,0,1,1,0,-1,-1,8,-14,3,3,10,6,1,-1,1,-1,1};
constexpr int8_t f3_0[]={8,7,12,7,6,-6,-2,-10,0,0,0,0,0,0,9,2,11,-4,-1,0,3,-13,4,2,0,0,-2,0,0,0,9,7};
constexpr int8_t f3_1[]={8,-6,2,0,6,-1,-3,-8,-7,-1,3,-1,-1,-15,3,2,0,0,2,2,0,0,5,1,0,0,0,-1,0,0,3,4};
constexpr int8_t f5_0[]={3,2,0,0,0,0,0,0,0,-5,0,0,4,3,0,0,-5,0,6,19,0,0,0,0,3,-6,65,-24,0,-2,2,27};
constexpr int8_t f5_1[]={-5,-10,3,2,-6,0,4,31,0,0,3,-3,0,0,3,-1,0,-6,-1,1,11,31,18,-23,0,0,0,-3,0,0,3,5};
constexpr int8_t f6_0[]={1,11,9,-9,-3,-4,0,-19,0,-5,-1,-3,-2,3,5,-6,0,0,0,0,0,0,0,0,3,-3,8,10,4,7,-31,-6};
constexpr int8_t f6_1[]={0,-1,-1,-7,4,1,-2,-1,-2,1,16,-8,8,-5,-13,-5,0,0,0,0,3,-5,-2,12,0,0,0,0,-2,16,-23,-3};
constexpr int8_t f7_0[]={-3,-2,0,0,0,0,0,0,7,-17,7,5,0,0,0,0,-1,-4,0,0,45,12,0,0,4,-3,12,11,20,19,-11,52};
constexpr int8_t f7_1[]={-8,-2,-1,-3,-4,-6,0,4,0,0,0,0,0,0,0,0,0,0,2,1,0,0,0,-5,0,0,4,-5,0,0,1,1};
constexpr int8_t f7_2[]={0,0,0,0,2,-31,19,1,-13,17,0,0,-12,-18,-5,0,0,-1,0,0,-1,-8,1,6,2,7,0,0,67,15,4,16};
constexpr int8_t f8_0[]={3,-2,6,16};
constexpr int8_t f10_0[]={-2,0,6,0,0,-41,0,-10,0,0,-3,0,0,0,0,-1,-6,-3,-7,2,6,-7,-12,-3,0,0,2,-1,0,0,2,-3};
constexpr int8_t f10_1[]={-2,0,0,0,14,0,0,0,5,-2,0,0,-14,-5,0,0,1,-17,0,-8,-22,0,-1,29,4,-2,-1,-1,-10,-3,3,-1};
constexpr int8_t f11_0[]={3,-1,0,0,0,-3,0,0,-8,-23,0,0,7,-4,0,0,0,0,0,0,0,0,0,0,7,-8,0,-16,-2,8,6,68};
constexpr int8_t f13_0[]={1,-4,0,0,-3,-3,5,-2,3,0,0,0,-3,0,3,0,0,1,0,0,0,6,0,-10,0,-3,0,0,0,-4,0,-4};
constexpr int8_t f13_1[]={0,-2,0,0,1,0,0,0,0,1,0,0,0,-2,0,0,-1,-1,2,-1,-2,0,1,0,0,2,0,-5,0,-2,0,-1};
constexpr int8_t f13_2[]={0,-1};
constexpr int8_t f15_0[]={3,-2,0,0,-6,-5,0,0,-13,-3,0,0,7,6,21,10,0,2,0,0,-9,-1,0,0,15,12,0,0,3,-13,33,66};
constexpr int8_t f17_0[]={-2,0,29,0,-3,0,23,0,0,0,45,0,0,0,18,0,2,-6,2,31,-10,-14,-3,-13,0,0,62,10,0,0,33,38};
constexpr int8_t f17_1[]={1,3,0,0,-10,2,0,0,0,0,0,0,-1,-7,0,0,1,31,-20,16,7,-2,19,-3,0,0,0,0,0,-5,6,1};
constexpr int8_t f19_0[]={16,-8,-4,-1,6,-16,1,-3,0,0,-2,-8,0,0,2,10,0,0,0,0,0,0,0,0,0,0,-3,-4,0,0,2,0};
constexpr int8_t f19_1[]={-2,5,7,-7,0,0,0,0,0,0,9,-23,0,0,0,0,2,0,-2,-10,0,-1,2,1,0,0,4,-7,0,0,10,20};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (!((a.inter && texture9[12]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[12]<=1))<<0) | (unsigned((raw<=224))<<1) | (unsigned((raw<=439))<<2) | (unsigned((texture9[28]<=67))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_1[(unsigned((texture9[12]<=1))<<0) | (unsigned((raw<=205))<<1) | (unsigned((texture9[28]<=67))<<2) | (unsigned((c<=1))<<3) | (unsigned((raw<=97))<<4)];
    d+=f0_2[(unsigned((texture9[28]<=63))<<0) | (unsigned((raw<=462))<<1) | (unsigned((texture9[29]<=4))<<2) | (unsigned((texture9[29]<=3))<<3) | (unsigned((raw<=391))<<4)];
    d+=f0_3[(unsigned((texture9[28]<=67))<<0) | (unsigned((texture9[29]<=3))<<1) | (unsigned((raw<=268))<<2) | (unsigned((raw<=224))<<3) | (unsigned((c<=7))<<4)];
    d+=f0_4[(unsigned((texture9[28]<=63))<<0) | (unsigned((raw<=97))<<1) | (unsigned((c<=1))<<2) | (unsigned((texture9[27]<=1))<<3) | (unsigned((texture9[29]<=3))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[28]<=65))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=220))<<2) | (unsigned((c<=12))<<3) | (unsigned((texture9[31]<=1))<<4)];
    d+=f1_1[(unsigned((texture9[28]<=65))<<0) | (unsigned((raw<=332))<<1) | (unsigned((c<=17))<<2) | (unsigned((raw<=220))<<3) | (unsigned((texture9[12]<=2))<<4)];
    d+=f1_2[(unsigned((texture9[28]<=65))<<0) | (unsigned((c<=21))<<1) | (unsigned((texture9[29]<=4))<<2) | (unsigned((raw<=412))<<3) | (unsigned((c<=19))<<4)];
    return finish(raw,d);
  }
  case 2: {
    int d=0;
    d+=f2_0[(unsigned((texture9[12]<=4))<<0) | (unsigned((c<=26))<<1) | (unsigned((raw<=401))<<2) | (unsigned((raw<=298))<<3) | (unsigned((texture9[27]<=1))<<4)];
    d+=f2_1[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=26))<<1) | (unsigned((raw<=401))<<2) | (unsigned((raw<=362))<<3) | (unsigned((texture9[28]<=66))<<4)];
    d+=f2_2[(unsigned((texture9[12]<=2))<<0) | (unsigned((texture9[28]<=66))<<1) | (unsigned((raw<=328))<<2) | (unsigned((c<=26))<<3) | (unsigned((raw<=401))<<4)];
    return finish(raw,d);
  }
  case 3: {
    int d=0;
    d+=f3_0[(unsigned((texture9[12]<=3))<<0) | (unsigned((raw<=443))<<1) | (unsigned((c<=28))<<2) | (unsigned((raw<=387))<<3) | (unsigned((texture9[29]<=3))<<4)];
    d+=f3_1[(unsigned((texture9[12]<=3))<<0) | (unsigned((raw<=462))<<1) | (unsigned((c<=28))<<2) | (unsigned((texture9[27]<=1))<<3) | (unsigned((raw<=413))<<4)];
    return finish(raw,d);
  }
  case 5: {
    int d=0;
    d+=f5_0[(unsigned((texture9[12]<=1))<<0) | (unsigned((raw<=19))<<1) | (unsigned((c<=47))<<2) | (unsigned((c<=57))<<3) | (unsigned((raw<=126))<<4)];
    d+=f5_1[(unsigned((texture9[27]<=1))<<0) | (unsigned((c<=58))<<1) | (unsigned((raw<=39))<<2) | (unsigned((c<=43))<<3) | (unsigned((texture9[12]<=2))<<4)];
    return finish(raw,d);
  }
  case 6: {
    int d=0;
    d+=f6_0[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=76))<<1) | (unsigned((texture9[27]<=1))<<2) | (unsigned((raw<=278))<<3) | (unsigned((raw<=47))<<4)];
    d+=f6_1[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=70))<<1) | (unsigned((raw<=65))<<2) | (unsigned((texture9[27]<=1))<<3) | (unsigned((raw<=33))<<4)];
    return finish(raw,d);
  }
  case 7: {
    int d=0;
    d+=f7_0[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=114))<<1) | (unsigned((raw<=16))<<2) | (unsigned((c<=128))<<3) | (unsigned((raw<=321))<<4)];
    d+=f7_1[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=149))<<1) | (unsigned((raw<=201))<<2) | (unsigned((c<=128))<<3) | (unsigned((c<=134))<<4)];
    d+=f7_2[(unsigned((texture9[27]<=1))<<0) | (unsigned((c<=114))<<1) | (unsigned((c<=117))<<2) | (unsigned((raw<=16))<<3) | (unsigned((texture9[12]<=4))<<4)];
    return finish(raw,d);
  }
  case 8: {
    int d=0;
    d+=f8_0[(unsigned((texture9[27]<=1))<<0) | (unsigned((raw<=132))<<1)];
    return finish(raw,d);
  }
  case 10: {
    int d=0;
    d+=f10_0[(unsigned((texture9[27]<=1))<<0) | (unsigned((raw<=362))<<1) | (unsigned((texture9[12]<=1))<<2) | (unsigned((raw<=329))<<3) | (unsigned((texture9[29]<=3))<<4)];
    d+=f10_1[(unsigned((texture9[27]<=1))<<0) | (unsigned((raw<=362))<<1) | (unsigned((c<=716))<<2) | (unsigned((texture9[29]<=3))<<3) | (unsigned((raw<=407))<<4)];
    return finish(raw,d);
  }
  case 11: {
    int d=0;
    d+=f11_0[(unsigned((texture9[12]<=1))<<0) | (unsigned((raw<=4))<<1) | (unsigned((texture9[27]<=1))<<2) | (unsigned((raw<=48))<<3) | (unsigned((raw<=9))<<4)];
    return finish(raw,d);
  }
  case 13: {
    int d=0;
    d+=f13_0[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=556))<<1) | (unsigned((c<=590))<<2) | (unsigned((texture9[27]<=1))<<3) | (unsigned((texture9[12]<=1))<<4)];
    d+=f13_1[(unsigned((texture9[12]<=3))<<0) | (unsigned((c<=556))<<1) | (unsigned((texture9[27]<=1))<<2) | (unsigned((texture9[12]<=1))<<3) | (unsigned((c<=590))<<4)];
    d+=f13_2[(unsigned((texture9[12]<=3))<<0)];
    return finish(raw,d);
  }
  case 15: {
    int d=0;
    d+=f15_0[(unsigned((texture9[27]<=1))<<0) | (unsigned((raw<=2))<<1) | (unsigned((c<=1243))<<2) | (unsigned((raw<=53))<<3) | (unsigned((texture9[12]<=1))<<4)];
    return finish(raw,d);
  }
  case 17: {
    int d=0;
    d+=f17_0[(unsigned((texture9[28]<=63))<<0) | (unsigned((raw<=34))<<1) | (unsigned((c<=1309))<<2) | (unsigned((raw<=15))<<3) | (unsigned((texture9[12]<=2))<<4)];
    d+=f17_1[(unsigned((texture9[28]<=63))<<0) | (unsigned((raw<=39))<<1) | (unsigned((c<=1322))<<2) | (unsigned((c<=1318))<<3) | (unsigned((raw<=87))<<4)];
    return finish(raw,d);
  }
  case 19: {
    int d=0;
    d+=f19_0[(unsigned((texture9[12]<=1))<<0) | (unsigned((c<=1344))<<1) | (unsigned((raw<=217))<<2) | (unsigned((c<=1291))<<3) | (unsigned((c<=1262))<<4)];
    d+=f19_1[(unsigned((texture9[27]<=1))<<0) | (unsigned((raw<=58))<<1) | (unsigned((c<=1343))<<2) | (unsigned((raw<=26))<<3) | (unsigned((c<=1344))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 12 && JVET_BJUT_ATG_E10_ST1_SCOPE == -1
namespace e10 {
const unsigned profile=12;
const unsigned identity=0xCF0Cu;
const char revision[]="E10-M1-ST1 id=12 module=C0 scope=-1 run=C0";
} // namespace e10
#include "ST1Calibration.h"
namespace e10 {
static constexpr int8_t routes[20][2]={{-1,-1},{-1,-1},{-1,-1},{-1,-1},{-1,-1},{0,0},{-1,-1},{-1,-1},{-1,-1},{-1,-1},{1,1},{2,2},{-1,3},{4,4},{-1,-1},{-1,-1},{-1,-1},{5,5},{-1,-1},{-1,-1}};
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &)
{
  const int slot=routes[families[c]][!(a.qp!=0&&a.qp<=94)];
  calSlot=int8_t(slot);
  if (slot<0) return raw;
  const int correction=st1::floor2(32*int(bias[slot])+512,10);
  return st1::parallel(int(raw),correction);
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 4 && JVET_BJUT_ATG_E10_ST1_SCOPE == 20
namespace e10 {
const unsigned profile=4;
const unsigned identity=0xD894u;
const char revision[]="E10-M1-ST1 id=04 module=V scope=20 run=V_split01";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={24,-22,-1,-57,-8,-19,-12,-54,42,0,20,-34,6,-22,0,-40,17,11,12,-12,-9,-15,-12,-24,20,11,29,-17,13,-9,2,-17};
constexpr int8_t f0_1[]={0,-28,0,0,32,-8,0,0,0,-25,0,-55,16,-4,-1,-25,0,28,0,0,96,57,0,0,0,-28,0,-50,11,-3,7,-11};
constexpr int8_t f0_2[]={16,-3,-4,1,22,-17,15,-24,2,-31,-5,-8,10,-53,-17,-36,6,2,-5,12,1,-29,-7,-26,1,-12,0,7,0,-40,9,-23};
constexpr int8_t f0_3[]={-5,0,4,11,37,0,3,-27,-3,-27,-9,-32,9,0,3,-35,11,11,12,16,57,0,63,2,8,13,-2,-27,40,-6,5,-32};
constexpr int8_t f0_4[]={-9,2,-52,0,-8,0,-22,27,1,8,-12,-25,13,30,-8,-25,-44,0,-4,-7,-6,-35,-1,-31,-2,0,-15,-18,16,25,2,-36};
constexpr int8_t f0_5[]={1,0,9,0,3,-8,-13,0,8,-19,14,0,-14,-18,-25,-14,-3,-12,13,-4,4,3,7,-9,3,-1,17,-13,-2,3,-10,-21};
constexpr int8_t f0_6[]={-57,-7,-6,1,7,-3,-11,6,4,-18,29,13,0,-12,-13,-6,-48,-20,-1,-10,0,0,24,9,-31,-8,-3,3,-10,-41,-28,-6};
constexpr int8_t f0_7[]={33,0,10,9,26,-3,-9,-4,0,0,2,-9,0,2,5,2,13,0,15,11,45,-22,-2,8,0,0,-2,-7,0,0,1,-3};
constexpr int8_t f0_8[]={-8,3,-12,-36,-1,2,-4,6,9,28,-9,-23,0,2,-23,2,13,31,-35,-41,5,5,-11,12,32,29,11,13,-9,-9,-35,-5};
constexpr int8_t f0_9[]={10,-12,9,5,0,8,0,7,-8,-34,9,-14,-11,-2,17,-7,0,0,-2,-2,0,0,0,1,0,0,4,-11,0,0,1,1};
constexpr int8_t f0_10[]={-6,0,-16,0,2,2,-27,-2,7,0,9,8,1,3,-14,-2,-6,-4,0,-4,-3,16,-15,-7,5,3,-14,5,-20,-4,-7,-6};
constexpr int8_t f0_11[]={-5,0,19,0,26,3,-1,0,2,0,-10,0,-2,-10,6,2,10,0,62,0,-26,0,0,0,-3,0,-22,0,2,-7,10,0};
constexpr int8_t f1_0[]={2,-8,6,-12,45,45,5,-1,9,-4,6,-11,-7,-3,-22,-24,8,-29,8,-12,30,2,-44,-41,12,0,8,0,-15,-13,-31,-32};
constexpr int8_t f1_1[]={-7,-10,3,-12,-3,-4,8,-13,0,0,28,23,0,0,-6,-6,-3,4,8,-16,0,7,6,-12,0,0,-5,5,0,0,-22,-29};
constexpr int8_t f1_2[]={-8,-10,15,4,2,9,0,-8,0,0,1,3,0,0,3,3,-3,-2,12,-1,-1,8,7,-4,0,0,-20,-24,0,0,-26,-33};
constexpr int8_t f1_3[]={-7,-3,-13,13,-5,3,-13,2,10,6,-3,16,-77,-30,-1,1,-10,-2,-12,9,0,3,-10,-2,-28,-21,-2,2,-16,-46,-16,-13};
constexpr int8_t f1_4[]={-10,-48,1,-12,-19,-43,-4,-7,0,0,2,-10,0,0,4,-13,-3,-26,-1,-10,1,-50,-1,8,0,0,6,2,0,0,-4,-6};
constexpr int8_t f1_5[]={-1,2,17,13,-8,0,-34,-14,-2,2,-26,5,1,3,2,-25,-4,1,8,19,-23,4,9,0,-15,4,1,-9,4,-2,-20,-8};
constexpr int8_t f1_6[]={-20,-3,0,0,-6,7,0,0,20,0,-31,10,3,0,-11,-16,-4,2,0,0,4,-1,0,0,20,-5,-12,5,13,-1,-14,-2};
constexpr int8_t f1_7[]={-29,3,2,0,-29,-3,21,-3,4,9,-34,2,-30,-13,-3,-18,0,12,-19,-7,-26,-5,10,5,0,-25,0,6,0,-11,-30,-3};
constexpr int8_t f1_8[]={-9,-12,9,-4,2,-47,-21,3,12,-9,12,-3,25,-26,41,96,1,-1,10,0,9,-17,26,5,4,-10,-10,0,-11,8,15,21};
constexpr int8_t f1_9[]={9,-2,15,6,16,-3,3,-31,9,-1,19,1,-18,-7,0,33,-9,1,-2,5,-3,1,48,4,-2,0,35,15,8,-1,15,-12};
constexpr int8_t f1_10[]={-2,-30,-4,2,3,-60,2,-15,9,-24,3,4,-19,37,-3,-12,20,-35,-3,-13,-4,-13,3,-1,16,-5,11,-20,-3,0,-1,4};
constexpr int8_t f1_11[]={-4,6,13,-32,-4,-2,-35,1,6,-4,0,9,17,-2,-8,1,1,1,-49,-1,4,0,-40,-16,1,-12,-5,7,18,0,-7,-2};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g>1) return raw;
  if (!((a.inter && texture9[12]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[114]<=152))<<0) | (unsigned((texture9[1]<=282))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((raw<=224))<<3) | (unsigned((texture9[119]<=30))<<4)];
    d+=f0_1[(unsigned((texture9[114]<=158))<<0) | (unsigned((texture9[1]<=128))<<1) | (unsigned((texture9[109]<=15))<<2) | (unsigned((texture9[36]<=24))<<3) | (unsigned((c<=1))<<4)];
    d+=f0_2[(unsigned((texture9[46]<=129))<<0) | (unsigned((texture9[119]<=30))<<1) | (unsigned((texture9[14]<=7))<<2) | (unsigned((texture9[1]<=367))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_3[(unsigned((texture9[5]<=14))<<0) | (unsigned((texture9[114]<=161))<<1) | (unsigned((raw<=97))<<2) | (unsigned((texture9[120]<=170))<<3) | (unsigned((texture9[0]<=528))<<4)];
    d+=f0_4[(unsigned((texture9[33]<=97))<<0) | (unsigned((texture9[46]<=125))<<1) | (unsigned((texture9[20]<=6))<<2) | (unsigned((raw<=391))<<3) | (unsigned((texture9[111]<=702))<<4)];
    d+=f0_5[(unsigned((texture9[37]<=18))<<0) | (unsigned((raw<=112))<<1) | (unsigned((texture9[114]<=147))<<2) | (unsigned((texture9[32]<=110))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_6[(unsigned((texture9[0]<=594))<<0) | (unsigned((raw<=439))<<1) | (unsigned((texture9[14]<=7))<<2) | (unsigned((texture9[20]<=6))<<3) | (unsigned((texture9[41]<=29))<<4)];
    d+=f0_7[(unsigned((texture9[114]<=161))<<0) | (unsigned((texture9[36]<=24))<<1) | (unsigned((texture9[6]<=1525))<<2) | (unsigned((texture9[37]<=20))<<3) | (unsigned((texture9[0]<=386))<<4)];
    d+=f0_8[(unsigned((texture9[119]<=31))<<0) | (unsigned((texture9[34]<=74))<<1) | (unsigned((texture9[36]<=22))<<2) | (unsigned((texture9[5]<=110))<<3) | (unsigned((raw<=112))<<4)];
    d+=f0_9[(unsigned((texture9[120]<=170))<<0) | (unsigned((c<=7))<<1) | (unsigned((texture9[114]<=152))<<2) | (unsigned((texture9[41]<=29))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_10[(unsigned((texture9[0]<=594))<<0) | (unsigned((texture9[2]<=176))<<1) | (unsigned((texture9[46]<=125))<<2) | (unsigned((raw<=205))<<3) | (unsigned((texture9[43]<=28))<<4)];
    d+=f0_11[(unsigned((texture9[37]<=18))<<0) | (unsigned((texture9[1]<=128))<<1) | (unsigned((texture9[37]<=19))<<2) | (unsigned((texture9[36]<=22))<<3) | (unsigned((c<=1))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[11]<=32))<<0) | (unsigned((texture9[112]<=830))<<1) | (unsigned((c<=14))<<2) | (unsigned((texture9[36]<=20))<<3) | (unsigned((texture9[1]<=236))<<4)];
    d+=f1_1[(unsigned((texture9[11]<=26))<<0) | (unsigned((c<=20))<<1) | (unsigned((texture9[114]<=164))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f1_2[(unsigned((texture9[24]<=0))<<0) | (unsigned((c<=22))<<1) | (unsigned((texture9[11]<=36))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[1]<=153))<<4)];
    d+=f1_3[(unsigned((texture9[22]<=716))<<0) | (unsigned((raw<=220))<<1) | (unsigned((texture9[36]<=19))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[114]<=162))<<4)];
    d+=f1_4[(unsigned((texture9[11]<=19))<<0) | (unsigned((raw<=432))<<1) | (unsigned((texture9[17]<=133))<<2) | (unsigned((raw<=332))<<3) | (unsigned((texture9[120]<=160))<<4)];
    d+=f1_5[(unsigned((texture9[113]<=808))<<0) | (unsigned((c<=13))<<1) | (unsigned((texture9[23]<=63))<<2) | (unsigned((texture9[45]<=152))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_6[(unsigned((texture9[11]<=45))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[45]<=158))<<2) | (unsigned((c<=21))<<3) | (unsigned((texture9[6]<=1890))<<4)];
    d+=f1_7[(unsigned((texture9[114]<=176))<<0) | (unsigned((texture9[11]<=45))<<1) | (unsigned((c<=15))<<2) | (unsigned((texture9[7]<=25))<<3) | (unsigned((raw<=131))<<4)];
    d+=f1_8[(unsigned((texture9[39]<=34))<<0) | (unsigned((texture9[42]<=33))<<1) | (unsigned((c<=12))<<2) | (unsigned((raw<=103))<<3) | (unsigned((texture9[1]<=661))<<4)];
    d+=f1_9[(unsigned((texture9[32]<=129))<<0) | (unsigned((c<=12))<<1) | (unsigned((texture9[23]<=63))<<2) | (unsigned((texture9[17]<=133))<<3) | (unsigned((texture9[113]<=1058))<<4)];
    d+=f1_10[(unsigned((texture9[1]<=121))<<0) | (unsigned((texture9[22]<=716))<<1) | (unsigned((c<=20))<<2) | (unsigned((texture9[11]<=32))<<3) | (unsigned((raw<=332))<<4)];
    d+=f1_11[(unsigned((texture9[112]<=830))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[113]<=808))<<2) | (unsigned((raw<=332))<<3) | (unsigned((texture9[36]<=20))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 6 && JVET_BJUT_ATG_E10_ST1_SCOPE == 20
namespace e10 {
const unsigned profile=6;
const unsigned identity=0xD8D4u;
const char revision[]="E10-M1-ST1 id=06 module=M scope=20 run=M_split01";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={49,0,29,0,96,0,83,0,32,16,12,-2,41,13,12,-1,0,0,0,0,0,0,0,0,-12,3,13,-19,83,-3,49,-6};
constexpr int8_t f0_1[]={20,9,34,20,6,-9,24,12,0,0,20,3,0,0,11,-11,0,-2,0,9,0,-17,0,-14,0,0,0,2,0,0,0,-1};
constexpr int8_t f0_2[]={17,-28,9,-17,0,-26,8,-1,18,-3,16,-8,16,-3,6,-4,1,-29,8,-7,-5,-22,-16,1,5,-20,10,-6,7,-17,4,1};
constexpr int8_t f0_3[]={-2,-1,18,-2,13,7,51,12,0,0,0,0,3,0,18,0,0,-9,0,-4,0,30,0,2,0,0,0,0,0,-2,0,-1};
constexpr int8_t f0_4[]={-1,0,39,41,-3,18,7,-3,0,-2,-23,-4,10,46,2,-1,-26,-23,0,0,-6,9,41,9,-18,-4,-27,-5,21,-11,2,0};
constexpr int8_t f0_5[]={-13,17,16,13,0,2,2,-1,0,-20,0,-8,0,8,0,2,-18,3,-24,13,11,14,-2,9,0,-13,0,3,0,27,0,0};
constexpr int8_t f0_6[]={9,-5,-3,1,14,-11,1,-16,0,14,0,-1,0,18,0,0,5,1,-11,-5,-5,-12,11,4,0,-2,0,1,0,1,0,0};
constexpr int8_t f0_7[]={-1,14,2,-1,-11,20,4,-11,-2,34,7,-2,4,-23,11,6,-3,18,11,-4,-1,-5,5,3,-3,7,-31,3,-2,12,-2,-1};
constexpr int8_t f0_8[]={0,0,10,0,-3,0,29,0,2,-1,-14,1,-9,1,-4,-1,3,0,31,0,4,0,26,0,4,0,-20,-5,14,0,16,-1};
constexpr int8_t f1_0[]={-7,-1,28,-13,0,3,0,-46,11,0,45,16,0,5,0,-18,0,0,0,0,0,2,0,-4,0,0,0,0,0,0,0,-9};
constexpr int8_t f1_1[]={-1,0,25,24,-3,0,26,-23,-4,7,53,20,-9,0,34,-1,0,6,0,0,0,2,0,-5,0,-25,0,0,0,-7,0,-15};
constexpr int8_t f1_2[]={1,-4,0,0,-2,0,0,0,-10,10,15,9,-1,8,13,-3,0,1,0,0,0,1,0,0,0,-2,0,15,0,-9,0,-10};
constexpr int8_t f1_3[]={2,14,28,11,-9,-1,-15,12,-1,-5,-2,-8,-9,-5,10,4,0,16,0,20,0,-3,0,-1,0,-3,0,2,0,0,0,0};
constexpr int8_t f1_4[]={1,10,1,-12,0,-10,0,13,-6,7,-3,-32,0,0,0,0,-2,12,2,5,0,-1,0,0,-3,-69,0,-9,0,16,0,2};
constexpr int8_t f1_5[]={-9,0,8,3,8,26,0,0,5,0,-1,-2,-2,-5,20,1,-2,3,13,0,-44,9,4,-4,-23,0,3,-2,-21,3,3,0};
constexpr int8_t f1_6[]={3,-1,-7,-3,-6,9,-8,18,1,-1,-4,-4,4,10,3,-5,-2,1,10,-1,6,-19,-1,1,0,1,0,-7,-16,-5,4,0};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g>1) return raw;
  if (!((a.inter && texture9[12] && a.channel==0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[73]<=16))<<0) | (unsigned((texture9[66]<=0))<<1) | (unsigned((c<=1))<<2) | (unsigned((texture9[73]<=19))<<3) | (unsigned((texture9[72]<=2))<<4)];
    d+=f0_1[(unsigned((texture9[73]<=17))<<0) | (unsigned((c<=6))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((c<=5))<<3) | (unsigned((texture9[73]<=14))<<4)];
    d+=f0_2[(unsigned((texture9[72]<=2))<<0) | (unsigned((texture9[73]<=14))<<1) | (unsigned((c<=5))<<2) | (unsigned((raw<=224))<<3) | (unsigned((texture9[67]<=0))<<4)];
    d+=f0_3[(unsigned((texture9[73]<=19))<<0) | (unsigned((c<=1))<<1) | (unsigned((texture9[67]<=2))<<2) | (unsigned((texture9[67]<=0))<<3) | (unsigned((texture9[72]<=2))<<4)];
    d+=f0_4[(unsigned((texture9[66]<=0))<<0) | (unsigned((texture9[68]<=8))<<1) | (unsigned((texture9[69]<=10))<<2) | (unsigned((texture9[73]<=16))<<3) | (unsigned((c<=1))<<4)];
    d+=f0_5[(unsigned((texture9[67]<=2))<<0) | (unsigned((raw<=439))<<1) | (unsigned((c<=7))<<2) | (unsigned((texture9[67]<=0))<<3) | (unsigned((texture9[66]<=0))<<4)];
    d+=f0_6[(unsigned((texture9[73]<=19))<<0) | (unsigned((c<=5))<<1) | (unsigned((raw<=159))<<2) | (unsigned((texture9[73]<=14))<<3) | (unsigned((texture9[68]<=8))<<4)];
    d+=f0_7[(unsigned((texture9[69]<=10))<<0) | (unsigned((texture9[68]<=8))<<1) | (unsigned((raw<=268))<<2) | (unsigned((texture9[72]<=2))<<3) | (unsigned((c<=6))<<4)];
    d+=f0_8[(unsigned((texture9[73]<=14))<<0) | (unsigned((texture9[72]<=2))<<1) | (unsigned((c<=1))<<2) | (unsigned((texture9[73]<=16))<<3) | (unsigned((raw<=112))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[73]<=19))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[73]<=16))<<2) | (unsigned((raw<=220))<<3) | (unsigned((texture9[73]<=9))<<4)];
    d+=f1_1[(unsigned((texture9[73]<=21))<<0) | (unsigned((c<=12))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((raw<=131))<<3) | (unsigned((texture9[73]<=10))<<4)];
    d+=f1_2[(unsigned((texture9[73]<=21))<<0) | (unsigned((c<=12))<<1) | (unsigned((texture9[66]<=0))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[73]<=16))<<4)];
    d+=f1_3[(unsigned((texture9[73]<=19))<<0) | (unsigned((raw<=332))<<1) | (unsigned((texture9[68]<=8))<<2) | (unsigned((c<=22))<<3) | (unsigned((texture9[73]<=16))<<4)];
    d+=f1_4[(unsigned((texture9[73]<=10))<<0) | (unsigned((raw<=332))<<1) | (unsigned((texture9[73]<=9))<<2) | (unsigned((c<=15))<<3) | (unsigned((texture9[67]<=1))<<4)];
    d+=f1_5[(unsigned((texture9[73]<=21))<<0) | (unsigned((c<=19))<<1) | (unsigned((raw<=332))<<2) | (unsigned((texture9[68]<=8))<<3) | (unsigned((texture9[66]<=0))<<4)];
    d+=f1_6[(unsigned((texture9[73]<=16))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=131))<<2) | (unsigned((texture9[66]<=0))<<3) | (unsigned((texture9[67]<=1))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 5 && JVET_BJUT_ATG_E10_ST1_SCOPE == 20
namespace e10 {
const unsigned profile=5;
const unsigned identity=0xD8B4u;
const char revision[]="E10-M1-ST1 id=05 module=R scope=20 run=R_split01";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={-3,0,28,0,-44,-64,-5,-40,4,0,18,0,8,-20,7,-8,4,0,22,0,-32,-34,0,-18,33,0,41,0,-17,-30,18,-10};
constexpr int8_t f0_1[]={-7,-35,-3,-30,0,-2,0,-10,0,-16,12,1,0,-20,0,-10,17,-29,63,29,0,6,0,14,31,-12,24,14,0,-17,0,-11};
constexpr int8_t f0_2[]={-38,0,66,0,-9,-16,20,-40,-20,0,96,0,-5,-15,77,-11,-43,0,-10,0,14,10,26,7,-16,0,0,0,15,-6,18,-8};
constexpr int8_t f0_3[]={-5,2,15,-4,0,-23,8,-7,24,2,32,-11,0,-10,-38,-1,-8,7,1,2,0,0,-22,-6,-22,18,45,-7,0,-5,0,-3};
constexpr int8_t f0_4[]={-19,-8,-16,-5,-11,5,-3,-3,0,-31,-9,0,0,-1,-1,-4,8,-7,4,0,-5,41,8,0,0,0,31,0,0,0,8,0};
constexpr int8_t f0_5[]={-4,0,0,0,-41,7,0,0,0,1,0,0,0,-5,0,0,23,-13,0,23,-32,0,34,-1,0,1,0,-22,0,-1,0,2};
constexpr int8_t f0_6[]={0,0,-14,-3,0,-20,-4,-7,0,0,2,-28,0,0,0,20,37,39,-4,3,66,-12,1,1,0,0,2,-3,0,0,18,-2};
constexpr int8_t f0_7[]={-12,0,5,0,14,0,2,0,-9,0,2,0,0,0,-1,7,-5,18,2,0,12,28,-9,0,-21,-21,0,0,7,-2,-1,7};
constexpr int8_t f0_8[]={33,9,-4,-7,-10,-66,-10,2,-3,-19,1,5,-33,-16,7,0,0,0,-25,-12,4,0,9,-3,0,5,-1,-1,0,5,4,0};
constexpr int8_t f0_9[]={0,1,0,-27,-35,1,32,-5,11,-5,0,0,-7,5,4,5,-1,1,0,-42,-4,2,-5,0,43,-7,0,0,-6,0,9,-1};
constexpr int8_t f0_10[]={2,-9,9,5,0,0,-1,-1,18,10,0,0,0,0,-3,1,4,-6,5,1,0,0,-3,0,6,12,0,0,0,0,6,-1};
constexpr int8_t f0_11[]={4,-10,66,12,-2,3,1,0,1,-2,2,3,0,18,-1,-6,0,1,0,-4,17,-2,7,-6,0,-4,6,-17,-1,1,4,-11};
constexpr int8_t f1_0[]={-13,-8,34,-20,0,-7,0,-89,1,-14,47,5,0,-20,0,-41,-9,-2,32,-31,0,5,0,-96,11,8,44,4,0,7,0,-36};
constexpr int8_t f1_1[]={-4,-4,14,-22,4,4,20,-42,23,-7,10,0,2,1,0,-12,-7,-7,31,-15,-7,2,13,-26,28,-9,40,5,10,13,34,-15};
constexpr int8_t f1_2[]={2,12,3,-6,-7,-3,12,5,-6,18,1,-13,-7,1,13,-1,0,0,7,6,0,0,5,6,0,0,10,-13,0,0,4,-11};
constexpr int8_t f1_3[]={0,1,0,20,6,-4,-11,-31,0,0,0,-28,-2,2,10,-14,0,4,0,27,-7,7,26,-12,0,0,0,-18,8,-3,6,-9};
constexpr int8_t f1_4[]={1,-21,-5,0,-1,4,7,-5,-27,-4,-2,-5,-1,0,7,0,0,0,2,2,0,0,-1,-5,0,0,31,18,0,0,-7,-2};
constexpr int8_t f1_5[]={29,8,0,-4,4,-2,1,0,-14,25,-2,-4,-13,7,-9,-11,6,11,18,1,3,-5,2,0,-9,3,13,-9,-9,-1,5,1};
constexpr int8_t f1_6[]={37,-33,5,52,96,-30,-13,0,-4,12,-1,27,18,6,5,0,4,16,10,26,-45,34,-17,0,-1,16,0,0,2,-7,1,0};
constexpr int8_t f1_7[]={12,-18,10,1,-7,4,-37,3,-11,0,0,1,-14,-3,0,-3,12,-5,5,-3,17,4,-42,11,6,1,0,1,-8,-5,0,-15};
constexpr int8_t f1_8[]={-1,0,-3,1,1,2,-18,1,-17,-7,-23,-5,9,16,0,-19,1,-8,-16,-9,-4,4,-33,-5,-5,11,31,2,11,1,-31,-1};
constexpr int8_t f1_9[]={-8,5,10,-6,-9,4,-8,-6,0,-3,0,-2,0,2,0,-3,-8,-6,6,-5,2,26,-14,-14,0,6,0,6,0,-3,0,-1};
constexpr int8_t f1_10[]={22,0,-26,-3,-9,2,-21,11,4,0,19,1,-8,0,25,-16,0,0,0,0,-8,-5,-24,-2,0,-6,0,-2,8,2,-14,-1};
constexpr int8_t f1_11[]={0,0,-10,0,12,0,1,0,7,0,-1,0,-1,-6,1,0,0,0,0,0,-10,0,17,0,0,0,0,0,0,3,-6,42};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g>1) return raw;
  if (!((a.inter && texture9[88]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[82]<=97))<<0) | (unsigned((texture9[94]<=4))<<1) | (unsigned((texture9[82]<=101))<<2) | (unsigned((raw<=224))<<3) | (unsigned((c<=6))<<4)];
    d+=f0_1[(unsigned((texture9[82]<=99))<<0) | (unsigned((texture9[94]<=4))<<1) | (unsigned((texture9[82]<=92))<<2) | (unsigned((texture9[76]<=10))<<3) | (unsigned((raw<=97))<<4)];
    d+=f0_2[(unsigned((texture9[82]<=104))<<0) | (unsigned((c<=1))<<1) | (unsigned((texture9[82]<=115))<<2) | (unsigned((texture9[96]<=0))<<3) | (unsigned((texture9[105]<=14))<<4)];
    d+=f0_3[(unsigned((texture9[82]<=106))<<0) | (unsigned((texture9[99]<=77))<<1) | (unsigned((texture9[105]<=9))<<2) | (unsigned((c<=1))<<3) | (unsigned((raw<=189))<<4)];
    d+=f0_4[(unsigned((texture9[76]<=10))<<0) | (unsigned((texture9[80]<=31))<<1) | (unsigned((raw<=391))<<2) | (unsigned((texture9[105]<=10))<<3) | (unsigned((texture9[91]<=19))<<4)];
    d+=f0_5[(unsigned((texture9[82]<=117))<<0) | (unsigned((c<=1))<<1) | (unsigned((raw<=350))<<2) | (unsigned((texture9[82]<=97))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_6[(unsigned((texture9[94]<=4))<<0) | (unsigned((texture9[82]<=115))<<1) | (unsigned((texture9[76]<=8))<<2) | (unsigned((texture9[82]<=90))<<3) | (unsigned((c<=7))<<4)];
    d+=f0_7[(unsigned((texture9[91]<=18))<<0) | (unsigned((texture9[105]<=14))<<1) | (unsigned((texture9[97]<=1))<<2) | (unsigned((texture9[82]<=99))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_8[(unsigned((texture9[82]<=106))<<0) | (unsigned((raw<=462))<<1) | (unsigned((texture9[99]<=77))<<2) | (unsigned((texture9[105]<=14))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_9[(unsigned((texture9[74]<=14))<<0) | (unsigned((texture9[97]<=1))<<1) | (unsigned((texture9[99]<=77))<<2) | (unsigned((texture9[82]<=92))<<3) | (unsigned((raw<=268))<<4)];
    d+=f0_10[(unsigned((texture9[96]<=0))<<0) | (unsigned((c<=7))<<1) | (unsigned((c<=6))<<2) | (unsigned((raw<=189))<<3) | (unsigned((texture9[82]<=101))<<4)];
    d+=f0_11[(unsigned((texture9[82]<=90))<<0) | (unsigned((raw<=112))<<1) | (unsigned((texture9[96]<=0))<<2) | (unsigned((texture9[76]<=10))<<3) | (unsigned((texture9[105]<=10))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[82]<=110))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[82]<=101))<<2) | (unsigned((raw<=332))<<3) | (unsigned((texture9[87]<=0))<<4)];
    d+=f1_1[(unsigned((texture9[80]<=35))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[100]<=0))<<2) | (unsigned((raw<=204))<<3) | (unsigned((texture9[89]<=1))<<4)];
    d+=f1_2[(unsigned((texture9[86]<=1))<<0) | (unsigned((c<=22))<<1) | (unsigned((texture9[100]<=1))<<2) | (unsigned((texture9[101]<=0))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_3[(unsigned((texture9[81]<=33))<<0) | (unsigned((c<=14))<<1) | (unsigned((texture9[77]<=13))<<2) | (unsigned((texture9[79]<=54))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_4[(unsigned((texture9[101]<=1))<<0) | (unsigned((c<=20))<<1) | (unsigned((texture9[80]<=36))<<2) | (unsigned((texture9[89]<=1))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_5[(unsigned((texture9[86]<=1))<<0) | (unsigned((c<=22))<<1) | (unsigned((texture9[87]<=0))<<2) | (unsigned((texture9[82]<=103))<<3) | (unsigned((texture9[100]<=1))<<4)];
    d+=f1_6[(unsigned((texture9[79]<=23))<<0) | (unsigned((texture9[87]<=0))<<1) | (unsigned((raw<=103))<<2) | (unsigned((texture9[81]<=35))<<3) | (unsigned((texture9[76]<=7))<<4)];
    d+=f1_7[(unsigned((texture9[105]<=16))<<0) | (unsigned((texture9[76]<=8))<<1) | (unsigned((c<=13))<<2) | (unsigned((texture9[80]<=34))<<3) | (unsigned((texture9[89]<=1))<<4)];
    d+=f1_8[(unsigned((texture9[80]<=35))<<0) | (unsigned((texture9[81]<=33))<<1) | (unsigned((texture9[89]<=1))<<2) | (unsigned((raw<=103))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_9[(unsigned((texture9[82]<=113))<<0) | (unsigned((c<=17))<<1) | (unsigned((texture9[105]<=12))<<2) | (unsigned((texture9[82]<=110))<<3) | (unsigned((raw<=220))<<4)];
    d+=f1_10[(unsigned((texture9[105]<=16))<<0) | (unsigned((texture9[76]<=7))<<1) | (unsigned((c<=15))<<2) | (unsigned((texture9[82]<=113))<<3) | (unsigned((raw<=103))<<4)];
    d+=f1_11[(unsigned((texture9[79]<=23))<<0) | (unsigned((texture9[87]<=0))<<1) | (unsigned((c<=22))<<2) | (unsigned((texture9[77]<=13))<<3) | (unsigned((c<=12))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 2 && JVET_BJUT_ATG_E10_ST1_SCOPE == 20
namespace e10 {
const unsigned profile=2;
const unsigned identity=0xD854u;
const char revision[]="E10-M1-ST1 id=02 module=S scope=20 run=S_split01";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={3,4,17,0,46,36,34,19,-6,-31,-14,-24,22,2,-1,-21,25,62,26,23,39,23,76,34,18,-5,4,-13,41,12,7,-8};
constexpr int8_t f0_1[]={-15,-13,21,-8,11,0,35,15,2,-21,3,-26,7,-5,18,1,-20,-34,9,-14,0,-8,20,3,-15,-22,-19,-31,-3,-11,10,-5};
constexpr int8_t f0_2[]={8,1,-74,21,30,38,-16,16,6,15,-4,7,27,42,3,28,5,1,-36,5,18,-7,-26,-18,8,38,-3,0,37,33,-3,17};
constexpr int8_t f0_3[]={3,-6,0,0,-7,-19,0,0,13,1,13,25,4,-2,20,6,2,-14,0,0,-12,-13,0,0,8,3,5,18,-2,-7,5,0};
constexpr int8_t f0_4[]={-2,14,-3,2,0,0,3,24,37,20,-6,-2,0,0,-2,9,-9,17,-12,6,0,0,0,-11,3,46,-7,6,0,0,0,96};
constexpr int8_t f0_5[]={-18,11,-14,-16,1,1,-3,-3,15,4,-17,-21,16,0,2,2,-8,-24,-4,8,0,-2,-2,-1,-10,-17,-15,-11,4,0,1,-2};
constexpr int8_t f0_6[]={-4,-8,1,35,4,19,9,27,-2,-15,2,8,-2,16,0,3,-1,7,1,8,0,1,3,6,-2,-19,0,-7,-4,0,1,6};
constexpr int8_t f0_7[]={8,2,0,4,-11,1,14,0,-5,-1,0,13,18,-1,28,0,4,-1,0,13,39,-2,0,-2,3,-1,0,1,-49,0,0,0};
constexpr int8_t f0_8[]={-2,-10,14,-8,-44,-8,0,-1,3,13,-29,-12,-4,3,2,-1,0,-5,0,-2,-17,-3,6,1,-13,7,0,-5,-10,-10,3,0};
constexpr int8_t f0_9[]={-2,6,-1,2,6,21,2,2,4,-8,-3,-1,-3,8,-13,38,-1,5,4,-2,-13,-4,-30,6,-6,-1,1,0,-19,19,-3,1};
constexpr int8_t f1_0[]={-26,-10,38,-1,0,1,0,-56,18,-21,20,10,0,-1,0,-15,-10,-3,44,9,0,1,0,-35,1,10,70,19,0,13,0,-1};
constexpr int8_t f1_1[]={-24,-7,34,4,40,5,-9,-2,0,0,-14,-12,0,0,49,26,0,-1,0,4,0,-10,0,-14,0,0,0,-5,0,0,0,16};
constexpr int8_t f1_2[]={-4,-17,-3,21,7,-2,-2,3,0,0,-10,-6,0,0,-4,-10,0,0,4,23,0,0,-16,-5,0,0,6,-4,0,0,10,1};
constexpr int8_t f1_3[]={-13,1,-1,8,-15,-2,3,3,0,0,0,0,0,0,0,0,0,-6,-6,-3,31,-4,20,3,4,-30,2,-1,7,-16,27,14};
constexpr int8_t f1_4[]={0,-3,0,0,-4,7,6,-6,8,1,0,0,-11,0,14,-4,0,-5,0,0,-3,3,7,4,8,1,0,0,0,0,-1,3};
constexpr int8_t f1_5[]={-25,-4,20,1,-2,0,13,13,0,0,0,-18,0,2,0,-8,0,0,0,0,12,-20,19,1,0,0,0,0,0,-4,0,2};
constexpr int8_t f1_6[]={0,-2,0,0,-6,-6,0,0,1,-4,0,0,4,-9,0,0,-5,2,1,3,5,-1,23,17,-7,18,-7,11,-4,-10,7,13};
constexpr int8_t f1_7[]={-22,-18,-9,0,2,0,0,-3,0,-5,0,2,0,-4,0,1,12,-19,2,0,-15,26,21,4,0,-55,0,-1,0,-17,0,-1};
constexpr int8_t f1_8[]={-36,-7,38,-30,4,0,9,-1,0,5,0,-3,2,1,0,0,2,-4,10,-23,-5,3,48,-4,0,-6,0,0,15,-2,3,6};
constexpr int8_t f1_9[]={-3,0,-12,1,-7,0,6,13,0,0,0,0,16,2,0,-1,0,0,-5,3,-1,0,11,4,0,0,0,0,-21,-5,0,-1};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g>1) return raw;
  if (!((a.lw0||a.aw0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q61=uint16_t(evidence.cover[1]);
    const uint16_t q62=uint16_t(evidence.thin[0]);
    const uint16_t q63=uint16_t(evidence.thin[1]);
    const uint16_t q66=uint16_t(evidence.narrow[0]);
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
    int d=0;
    d+=f0_0[(unsigned((q67<=1))<<0) | (unsigned((q66<=5))<<1) | (unsigned((q62<=3))<<2) | (unsigned((q79<=3))<<3) | (unsigned((raw<=224))<<4)];
    d+=f0_1[(unsigned((q79<=2))<<0) | (unsigned((q63<=4))<<1) | (unsigned((raw<=350))<<2) | (unsigned((q66<=1))<<3) | (unsigned((q67<=1))<<4)];
    d+=f0_2[(unsigned((q61<=2))<<0) | (unsigned((q79<=4))<<1) | (unsigned((q62<=3))<<2) | (unsigned((raw<=462))<<3) | (unsigned((q66<=2))<<4)];
    d+=f0_3[(unsigned((q67<=1))<<0) | (unsigned((raw<=205))<<1) | (unsigned((q79<=2))<<2) | (unsigned((raw<=391))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_4[(unsigned((q63<=4))<<0) | (unsigned((q79<=4))<<1) | (unsigned((raw<=97))<<2) | (unsigned((c<=1))<<3) | (unsigned((q61<=2))<<4)];
    d+=f0_5[(unsigned((q66<=1))<<0) | (unsigned((q67<=5))<<1) | (unsigned((raw<=439))<<2) | (unsigned((q62<=3))<<3) | (unsigned((q79<=2))<<4)];
    d+=f0_6[(unsigned((q61<=2))<<0) | (unsigned((raw<=268))<<1) | (unsigned((q62<=3))<<2) | (unsigned((c<=5))<<3) | (unsigned((q66<=2))<<4)];
    d+=f0_7[(unsigned((q79<=4))<<0) | (unsigned((raw<=149))<<1) | (unsigned((c<=1))<<2) | (unsigned((q67<=5))<<3) | (unsigned((q66<=2))<<4)];
    d+=f0_8[(unsigned((q79<=2))<<0) | (unsigned((c<=7))<<1) | (unsigned((raw<=391))<<2) | (unsigned((q67<=5))<<3) | (unsigned((q62<=3))<<4)];
    d+=f0_9[(unsigned((q63<=4))<<0) | (unsigned((q62<=3))<<1) | (unsigned((q61<=2))<<2) | (unsigned((c<=1))<<3) | (unsigned((q67<=1))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q50=uint16_t(this->a.aw0);
    const uint16_t q51=uint16_t(this->a.ah0);
    const uint16_t q54=uint16_t(evidence.pieces[0]);
    const uint16_t q55=uint16_t(evidence.pieces[1]);
    const uint16_t q61=uint16_t(evidence.cover[1]);
    const uint16_t q67=uint16_t(evidence.narrow[1]);
    const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
    const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
    int d=0;
    d+=f1_0[(unsigned((q79<=5))<<0) | (unsigned((c<=15))<<1) | (unsigned((q79<=3))<<2) | (unsigned((raw<=220))<<3) | (unsigned((q61<=7))<<4)];
    d+=f1_1[(unsigned((q79<=6))<<0) | (unsigned((q67<=8))<<1) | (unsigned((c<=15))<<2) | (unsigned((q50<=0))<<3) | (unsigned((q79<=2))<<4)];
    d+=f1_2[(unsigned((q54<=1))<<0) | (unsigned((c<=22))<<1) | (unsigned((q79<=3))<<2) | (unsigned((raw<=103))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_3[(unsigned((q79<=6))<<0) | (unsigned((raw<=332))<<1) | (unsigned((q61<=7))<<2) | (unsigned((c<=12))<<3) | (unsigned((c<=20))<<4)];
    d+=f1_4[(unsigned((q67<=8))<<0) | (unsigned((c<=13))<<1) | (unsigned((c<=22))<<2) | (unsigned((q55<=1))<<3) | (unsigned((q51<=4))<<4)];
    d+=f1_5[(unsigned((q78<=9))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=332))<<2) | (unsigned((q79<=4))<<3) | (unsigned((raw<=131))<<4)];
    d+=f1_6[(unsigned((q51<=3))<<0) | (unsigned((c<=12))<<1) | (unsigned((raw<=131))<<2) | (unsigned((q67<=5))<<3) | (unsigned((c<=15))<<4)];
    d+=f1_7[(unsigned((q79<=5))<<0) | (unsigned((raw<=432))<<1) | (unsigned((q54<=1))<<2) | (unsigned((q79<=2))<<3) | (unsigned((c<=20))<<4)];
    d+=f1_8[(unsigned((q78<=9))<<0) | (unsigned((q51<=3))<<1) | (unsigned((raw<=412))<<2) | (unsigned((q54<=1))<<3) | (unsigned((c<=13))<<4)];
    d+=f1_9[(unsigned((q61<=7))<<0) | (unsigned((raw<=204))<<1) | (unsigned((c<=17))<<2) | (unsigned((c<=14))<<3) | (unsigned((q79<=2))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 7 && JVET_BJUT_ATG_E10_ST1_SCOPE == 20
namespace e10 {
const unsigned profile=7;
const unsigned identity=0xD8F4u;
const char revision[]="E10-M1-ST1 id=07 module=X scope=20 run=X_split01";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={25,-33,-17,-49,38,-1,-2,-17,-41,-31,-25,-86,-6,-19,-16,-45,13,-16,-19,-38,18,-8,1,-19,-24,-21,-20,-46,-22,-20,-15,-39};
constexpr int8_t f0_1[]={15,-2,4,-16,-15,-16,8,-26,25,9,14,-10,-8,-12,-21,-29,17,-2,11,-18,0,-7,2,-27,54,21,96,24,0,-2,26,-27};
constexpr int8_t f0_2[]={0,-65,0,0,9,-6,0,-19,-20,-31,0,0,5,-12,-14,-14,15,-32,0,0,22,1,43,45,-8,-23,0,0,18,-9,6,-7};
constexpr int8_t f0_3[]={10,-7,-4,-5,-5,-11,-4,-2,16,7,3,-7,7,-4,2,2,0,12,-16,-13,25,-13,-9,-8,-5,20,-23,-20,6,-16,-21,-14};
constexpr int8_t f0_4[]={1,-8,13,-9,8,-6,5,15,-3,-15,-15,-12,7,-4,29,-11,1,-3,6,-20,7,0,19,7,-8,-8,-7,-13,-3,-4,21,3};
constexpr int8_t f0_5[]={-8,1,7,-1,0,0,-2,-1,5,17,13,-21,0,0,4,-11,0,-15,11,-4,0,0,5,-11,-6,-17,-2,-3,0,0,0,1};
constexpr int8_t f0_6[]={1,-1,-2,2,-2,-7,-2,-9,8,8,30,-3,-4,-1,-20,-15,1,-1,-16,-3,2,-15,19,11,9,3,-5,3,-1,-6,-9,6};
constexpr int8_t f0_7[]={1,-10,-2,8,0,0,-4,6,5,-20,-4,60,0,-1,-4,-1,9,-2,-3,-8,-15,-1,-30,16,5,-1,4,4,-14,1,-4,-5};
constexpr int8_t f0_8[]={0,2,-7,0,-7,11,-22,-4,2,4,15,9,-5,58,-3,11,0,7,0,4,-12,-2,0,0,0,9,0,-18,-10,-12,-2,-9};
constexpr int8_t f0_9[]={-1,2,0,0,10,1,1,-7,-5,-13,0,0,3,-9,-1,0,1,2,0,0,-4,-6,-22,1,1,-3,0,0,-2,1,1,0};
constexpr int8_t f1_0[]={-1,-3,12,-32,9,3,0,-59,4,3,20,-3,28,3,11,-26,0,0,25,-27,0,0,7,-77,0,0,49,15,0,0,35,-23};
constexpr int8_t f1_1[]={1,-1,9,-12,13,4,0,-29,-15,0,7,3,-7,-5,18,-22,0,0,16,-7,0,0,12,-32,0,0,32,29,0,0,34,0};
constexpr int8_t f1_2[]={0,0,7,-24,0,0,0,0,0,0,6,-14,0,0,0,0,0,3,0,-10,-18,-13,8,0,0,0,16,-7,0,0,37,17};
constexpr int8_t f1_3[]={-13,15,1,1,0,0,0,0,20,-11,9,-3,0,0,0,0,0,0,2,-6,-18,15,4,4,7,1,52,-10,51,-34,-8,-7};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g>1) return raw;
  if (!((a.inter && texture9[143]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    int d=0;
    d+=f0_0[(unsigned((texture9[139]<=141))<<0) | (unsigned((texture9[131]<=162))<<1) | (unsigned((raw<=268))<<2) | (unsigned((texture9[141]<=134))<<3) | (unsigned((c<=5))<<4)];
    d+=f0_1[(unsigned((texture9[139]<=149))<<0) | (unsigned((texture9[125]<=236))<<1) | (unsigned((texture9[141]<=134))<<2) | (unsigned((raw<=112))<<3) | (unsigned((texture9[124]<=283))<<4)];
    d+=f0_2[(unsigned((texture9[131]<=108))<<0) | (unsigned((c<=1))<<1) | (unsigned((c<=7))<<2) | (unsigned((texture9[139]<=149))<<3) | (unsigned((texture9[124]<=283))<<4)];
    d+=f0_3[(unsigned((texture9[131]<=52))<<0) | (unsigned((c<=5))<<1) | (unsigned((texture9[125]<=236))<<2) | (unsigned((raw<=205))<<3) | (unsigned((texture9[139]<=130))<<4)];
    d+=f0_4[(unsigned((texture9[139]<=140))<<0) | (unsigned((raw<=97))<<1) | (unsigned((texture9[124]<=283))<<2) | (unsigned((texture9[131]<=136))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f0_5[(unsigned((texture9[141]<=134))<<0) | (unsigned((c<=7))<<1) | (unsigned((c<=5))<<2) | (unsigned((texture9[136]<=30))<<3) | (unsigned((texture9[125]<=236))<<4)];
    d+=f0_6[(unsigned((texture9[139]<=149))<<0) | (unsigned((texture9[131]<=52))<<1) | (unsigned((c<=1))<<2) | (unsigned((raw<=149))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f0_7[(unsigned((texture9[125]<=340))<<0) | (unsigned((c<=1))<<1) | (unsigned((texture9[131]<=162))<<2) | (unsigned((raw<=189))<<3) | (unsigned((texture9[136]<=30))<<4)];
    d+=f0_8[(unsigned((texture9[124]<=283))<<0) | (unsigned((texture9[131]<=52))<<1) | (unsigned((texture9[141]<=134))<<2) | (unsigned((raw<=97))<<3) | (unsigned((texture9[139]<=130))<<4)];
    d+=f0_9[(unsigned((texture9[139]<=149))<<0) | (unsigned((raw<=268))<<1) | (unsigned((raw<=350))<<2) | (unsigned((c<=6))<<3) | (unsigned((texture9[131]<=103))<<4)];
    return finish(raw,d);
  }
  case 1: {
    int d=0;
    d+=f1_0[(unsigned((texture9[139]<=158))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[141]<=146))<<2) | (unsigned((raw<=332))<<3) | (unsigned((c<=12))<<4)];
    d+=f1_1[(unsigned((texture9[139]<=158))<<0) | (unsigned((c<=15))<<1) | (unsigned((texture9[138]<=141))<<2) | (unsigned((raw<=131))<<3) | (unsigned((c<=12))<<4)];
    d+=f1_2[(unsigned((texture9[139]<=152))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=81))<<2) | (unsigned((c<=12))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_3[(unsigned((texture9[139]<=152))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=103))<<2) | (unsigned((texture9[138]<=141))<<3) | (unsigned((raw<=412))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 4 && JVET_BJUT_ATG_E10_ST1_SCOPE == 2
namespace e10 {
const unsigned profile=4;
const unsigned identity=0xD882u;
const char revision[]="E10-M1-ST1 id=04 module=V scope=2 run=V_f02";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f2_0[]={-18,5,-48,19,-34,-9,-14,15,-28,27,4,47,-20,-6,6,26,-14,18,-26,30,-22,7,3,33,3,39,-12,65,1,-1,15,33};
constexpr int8_t f2_1[]={6,13,-22,38,0,-20,0,0,1,21,-28,56,0,-2,0,26,-16,0,-14,-2,0,0,0,0,-2,10,0,52,0,19,0,37};
constexpr int8_t f2_2[]={-21,0,21,0,-7,0,-9,0,-19,0,28,0,-34,0,-10,28,-18,0,-1,0,8,0,8,0,-11,-29,-3,-2,-9,19,5,53};
constexpr int8_t f2_3[]={9,-6,23,30,-9,-9,-25,-1,-11,-5,-7,25,-8,10,-23,27,1,0,12,16,-26,-7,-18,-4,12,7,3,13,-7,2,3,18};
constexpr int8_t f2_4[]={2,0,0,0,7,1,-10,0,-12,28,0,0,0,35,-14,7,-1,0,0,0,7,0,-9,0,-3,38,0,0,15,50,-5,9};
constexpr int8_t f2_5[]={5,0,6,0,26,0,-6,0,-4,0,25,0,9,0,9,0,-4,16,27,42,16,0,11,0,0,39,17,29,0,32,-8,19};
constexpr int8_t f2_6[]={-5,7,19,28,0,6,1,16,2,17,-1,23,-1,20,-4,5,-6,-39,2,24,-4,-1,-4,7,-2,-10,12,23,-2,13,3,9};
constexpr int8_t f2_7[]={1,0,5,0,-13,0,1,0,-3,-3,10,0,4,41,16,-29,-4,0,-7,0,-9,0,9,0,1,-41,16,10,-2,24,-5,-33};
constexpr int8_t f2_8[]={6,-24,-10,-4,10,7,4,5,9,-5,-2,-3,-5,-18,4,-4,0,0,-25,23,0,0,-7,-2,0,0,11,11,0,0,1,-1};
constexpr int8_t f2_9[]={5,20,6,-64,12,4,25,-2,-5,1,16,13,-2,7,-11,36,-3,5,-10,10,4,17,-4,2,-1,13,11,21,-1,3,0,7};
constexpr int8_t f2_10[]={-1,5,12,-10,-3,-5,0,-3,12,0,1,0,9,0,-3,0,-5,20,5,-3,6,21,3,-5,-4,1,-1,1,2,0,-1,5};
constexpr int8_t f2_11[]={4,1,-7,3,-37,5,-3,22,8,7,-7,4,-5,2,-17,-8,1,-8,-22,2,-17,2,23,1,6,-2,-4,3,-1,0,-1,0};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g!=2) return raw;
  if (!((a.inter && texture9[12]))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 2: {
    int d=0;
    d+=f2_0[(unsigned((texture9[47]<=146))<<0) | (unsigned((texture9[1]<=97))<<1) | (unsigned((texture9[121]<=33))<<2) | (unsigned((texture9[114]<=143))<<3) | (unsigned((c<=26))<<4)];
    d+=f2_1[(unsigned((texture9[114]<=149))<<0) | (unsigned((texture9[14]<=3))<<1) | (unsigned((texture9[38]<=11))<<2) | (unsigned((texture9[1]<=223))<<3) | (unsigned((texture9[42]<=33))<<4)];
    d+=f2_2[(unsigned((texture9[3]<=6))<<0) | (unsigned((texture9[114]<=155))<<1) | (unsigned((texture9[20]<=250))<<2) | (unsigned((texture9[3]<=462))<<3) | (unsigned((texture9[32]<=122))<<4)];
    d+=f2_3[(unsigned((texture9[14]<=14))<<0) | (unsigned((texture9[38]<=19))<<1) | (unsigned((texture9[37]<=21))<<2) | (unsigned((texture9[1]<=560))<<3) | (unsigned((texture9[120]<=164))<<4)];
    d+=f2_4[(unsigned((texture9[10]<=3))<<0) | (unsigned((texture9[38]<=11))<<1) | (unsigned((texture9[38]<=17))<<2) | (unsigned((texture9[5]<=67))<<3) | (unsigned((texture9[0]<=458))<<4)];
    d+=f2_5[(unsigned((texture9[10]<=3))<<0) | (unsigned((texture9[11]<=9))<<1) | (unsigned((texture9[0]<=277))<<2) | (unsigned((texture9[37]<=20))<<3) | (unsigned((texture9[3]<=462))<<4)];
    d+=f2_6[(unsigned((texture9[3]<=27))<<0) | (unsigned((texture9[32]<=110))<<1) | (unsigned((texture9[121]<=33))<<2) | (unsigned((raw<=328))<<3) | (unsigned((texture9[42]<=33))<<4)];
    d+=f2_7[(unsigned((texture9[5]<=2))<<0) | (unsigned((raw<=72))<<1) | (unsigned((texture9[114]<=146))<<2) | (unsigned((texture9[33]<=131))<<3) | (unsigned((texture9[119]<=31))<<4)];
    d+=f2_8[(unsigned((texture9[5]<=67))<<0) | (unsigned((texture9[37]<=21))<<1) | (unsigned((texture9[110]<=881))<<2) | (unsigned((raw<=401))<<3) | (unsigned((texture9[37]<=18))<<4)];
    d+=f2_9[(unsigned((texture9[11]<=9))<<0) | (unsigned((texture9[14]<=17))<<1) | (unsigned((texture9[110]<=955))<<2) | (unsigned((texture9[3]<=462))<<3) | (unsigned((texture9[37]<=21))<<4)];
    d+=f2_10[(unsigned((texture9[38]<=11))<<0) | (unsigned((texture9[121]<=33))<<1) | (unsigned((texture9[0]<=458))<<2) | (unsigned((texture9[42]<=32))<<3) | (unsigned((texture9[14]<=76))<<4)];
    d+=f2_11[(unsigned((texture9[114]<=158))<<0) | (unsigned((raw<=298))<<1) | (unsigned((texture9[10]<=245))<<2) | (unsigned((texture9[1]<=560))<<3) | (unsigned((texture9[37]<=21))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 8 && JVET_BJUT_ATG_E10_ST1_SCOPE == 20
namespace e10 {
const unsigned profile=8;
const unsigned identity=0xD914u;
const char revision[]="E10-M1-ST1 id=08 module=P scope=20 run=P_split01";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f0_0[]={0,0,-29,56,0,0,0,0,0,0,-18,96,0,0,0,0,-43,0,-16,44,-20,0,3,0,-51,0,21,-12,-19,0,7,0};
constexpr int8_t f0_1[]={-7,0,0,0,2,0,-5,22,0,0,0,0,23,0,0,41,-35,0,-74,0,-26,0,0,0,2,0,-11,0,9,0,-16,0};
constexpr int8_t f0_2[]={-33,0,-3,0,0,0,-2,0,0,0,0,0,0,0,0,0,2,0,12,0,0,0,0,0,-15,19,-1,0,0,0,0,0};
constexpr int8_t f0_3[]={0,-12,38,-1,0,0,0,0,0,0,-46,2,0,0,0,0,0,-4,-6,2,0,-71,-35,-10,0,0,8,10,0,0,-5,1};
constexpr int8_t f0_4[]={0,0,-2,-6,0,0,0,0,-7,0,0,-14,0,0,0,0,0,0,3,3,0,0,-5,-6,-22,2,2,-5,-9,56,9,-12};
constexpr int8_t f0_5[]={0,0,0,0,-1,0,36,68,0,42,0,-10,-16,2,-3,1,-3,33,-1,-5,-5,18,2,2,-7,0,0,0,-33,6,-11,-6};
constexpr int8_t f0_6[]={5,-2,13,2,0,0,-2,1,1,3,-10,6,0,0,-3,-4,-30,4,-20,-9,0,0,-2,-1,-37,-5,56,8,0,0,-5,3};
constexpr int8_t f0_7[]={-9,3,5,-1,-7,8,-3,-8,0,3,0,0,-1,-1,-1,5,0,-2,0,3,0,-11,0,-18,0,-6,0,-1,0,9,0,-3};
constexpr int8_t f0_8[]={-9,-17,0,13,-3,0,-4,0,-12,1,1,-4,2,27,13,-27,0,0,-3,-13,0,0,-2,0,0,0,2,-2,0,0,-1,-4};
constexpr int8_t f0_9[]={8,-6,0,0,11,3,18,2,-3,1,0,0,3,-3,-2,1,-7,5,0,0,0,1,-35,-3,0,-1,0,0,0,-4,-2,3};
constexpr int8_t f0_10[]={-9,0,17,2,14,-8,1,-4,0,0,0,0,-5,-5,1,0,0,0,4,2,0,0,10,8,0,0,0,0,10,0,-1,0};
constexpr int8_t f1_0[]={-5,10,0,37,0,0,0,0,0,0,25,0,0,0,0,0,-2,-16,7,1,-1,0,-71,0,15,-18,13,1,9,0,-16,0};
constexpr int8_t f1_1[]={-1,0,0,0,1,0,0,0,-12,-12,0,0,18,-7,-4,23,10,0,0,0,-4,0,0,0,-1,9,0,0,3,-9,0,-1};
constexpr int8_t f1_2[]={-2,1,-5,-1,-24,-31,21,0,12,0,26,8,-3,2,32,83,0,0,4,1,0,0,3,-13,0,0,12,-2,0,0,-7,-19};
constexpr int8_t f1_3[]={-3,0,-8,-17,-3,3,5,-3,0,0,2,0,0,0,0,-53,2,3,2,-6,-1,9,12,0,0,0,3,0,0,0,0,-8};
constexpr int8_t f1_4[]={0,2,-5,-1,-15,-27,-9,0,1,-1,7,1,-6,3,18,55,0,0,1,-3,0,0,6,-12,0,0,3,1,0,0,-4,-10};
constexpr int8_t f1_5[]={0,18,0,-1,0,0,0,-2,0,0,-7,20,-1,8,7,-17,0,-5,0,-21,0,0,0,-18,0,-2,0,-10,-9,0,0,1};
constexpr int8_t f1_6[]={-1,0,11,-9,0,0,0,0,0,0,-1,0,0,0,0,0,7,1,2,-18,21,-6,3,1,0,0,-5,23,0,0,3,-1};
constexpr int8_t f1_7[]={-1,1,1,-7,-12,11,4,5,0,0,0,0,15,31,1,-4,0,0,0,0,-10,2,-4,0,0,0,0,0,-22,-12,-5,-8};
constexpr int8_t f1_8[]={0,1,0,1,0,0,0,5,0,-9,0,0,3,18,3,-4,0,-8,0,-2,0,0,0,42,0,-15,0,1,0,0,0,0};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g>1) return raw;
  if (!((a.phase!=0))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 0: {
    const uint16_t q42=uint16_t(this->a.depth);
    const uint16_t q44=uint16_t(this->a.bt);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q68=uint16_t(clip(w+h));
    int d=0;
    d+=f0_0[(unsigned((q47<=4))<<0) | (unsigned((q44<=2))<<1) | (unsigned((q68<=12))<<2) | (unsigned((raw<=97))<<3) | (unsigned((q68<=14))<<4)];
    d+=f0_1[(unsigned((q47<=4))<<0) | (unsigned((q47<=11))<<1) | (unsigned((q44<=1))<<2) | (unsigned((c<=1))<<3) | (unsigned((q68<=8))<<4)];
    d+=f0_2[(unsigned((q47<=4))<<0) | (unsigned((q68<=12))<<1) | (unsigned((q68<=10))<<2) | (unsigned((q44<=0))<<3) | (unsigned((q44<=1))<<4)];
    d+=f0_3[(unsigned((q44<=2))<<0) | (unsigned((c<=6))<<1) | (unsigned((q68<=8))<<2) | (unsigned((c<=1))<<3) | (unsigned((q68<=12))<<4)];
    d+=f0_4[(unsigned((q47<=11))<<0) | (unsigned((q68<=14))<<1) | (unsigned((raw<=112))<<2) | (unsigned((q44<=1))<<3) | (unsigned((raw<=224))<<4)];
    d+=f0_5[(unsigned((q47<=59))<<0) | (unsigned((raw<=391))<<1) | (unsigned((c<=5))<<2) | (unsigned((q68<=10))<<3) | (unsigned((q42<=3))<<4)];
    d+=f0_6[(unsigned((q44<=2))<<0) | (unsigned((q68<=11))<<1) | (unsigned((q68<=10))<<2) | (unsigned((raw<=159))<<3) | (unsigned((q47<=18))<<4)];
    d+=f0_7[(unsigned((q47<=59))<<0) | (unsigned((raw<=268))<<1) | (unsigned((q42<=3))<<2) | (unsigned((q44<=1))<<3) | (unsigned((q47<=18))<<4)];
    d+=f0_8[(unsigned((q47<=11))<<0) | (unsigned((q68<=14))<<1) | (unsigned((raw<=112))<<2) | (unsigned((c<=1))<<3) | (unsigned((q68<=8))<<4)];
    d+=f0_9[(unsigned((q44<=2))<<0) | (unsigned((raw<=205))<<1) | (unsigned((raw<=268))<<2) | (unsigned((q68<=12))<<3) | (unsigned((q47<=18))<<4)];
    d+=f0_10[(unsigned((q68<=10))<<0) | (unsigned((c<=7))<<1) | (unsigned((raw<=439))<<2) | (unsigned((raw<=350))<<3) | (unsigned((q47<=18))<<4)];
    return finish(raw,d);
  }
  case 1: {
    const uint16_t q40=uint16_t(this->a.lw);
    const uint16_t q41=uint16_t(this->a.lh);
    const uint16_t q47=uint16_t(this->a.legal);
    const uint16_t q69=uint16_t(clip(16+w-h));
    int d=0;
    d+=f1_0[(unsigned((q69<=15))<<0) | (unsigned((q41<=5))<<1) | (unsigned((c<=15))<<2) | (unsigned((raw<=220))<<3) | (unsigned((c<=22))<<4)];
    d+=f1_1[(unsigned((q69<=15))<<0) | (unsigned((q47<=33))<<1) | (unsigned((c<=22))<<2) | (unsigned((q47<=62))<<3) | (unsigned((q40<=5))<<4)];
    d+=f1_2[(unsigned((q40<=6))<<0) | (unsigned((q47<=62))<<1) | (unsigned((c<=13))<<2) | (unsigned((raw<=204))<<3) | (unsigned((q47<=33))<<4)];
    d+=f1_3[(unsigned((q40<=5))<<0) | (unsigned((c<=20))<<1) | (unsigned((q41<=5))<<2) | (unsigned((c<=15))<<3) | (unsigned((raw<=332))<<4)];
    d+=f1_4[(unsigned((q40<=6))<<0) | (unsigned((q47<=62))<<1) | (unsigned((c<=13))<<2) | (unsigned((raw<=332))<<3) | (unsigned((q47<=33))<<4)];
    d+=f1_5[(unsigned((q41<=7))<<0) | (unsigned((c<=12))<<1) | (unsigned((raw<=412))<<2) | (unsigned((q47<=33))<<3) | (unsigned((q40<=6))<<4)];
    d+=f1_6[(unsigned((q40<=5))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=131))<<2) | (unsigned((c<=13))<<3) | (unsigned((raw<=200))<<4)];
    d+=f1_7[(unsigned((q41<=5))<<0) | (unsigned((c<=15))<<1) | (unsigned((raw<=131))<<2) | (unsigned((raw<=81))<<3) | (unsigned((q47<=33))<<4)];
    d+=f1_8[(unsigned((q41<=7))<<0) | (unsigned((raw<=432))<<1) | (unsigned((q47<=33))<<2) | (unsigned((q69<=16))<<3) | (unsigned((q40<=5))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#elif JVET_BJUT_ATG_E10_ST1 == 10 && JVET_BJUT_ATG_E10_ST1_SCOPE == 13
namespace e10 {
const unsigned profile=10;
const unsigned identity=0xD94Du;
const char revision[]="E10-M1-ST1 id=10 module=K scope=13 run=K_f13";
} // namespace e10
#include "ST1Odds.h"
namespace e10 {
namespace {
constexpr int8_t f13_0[]={10,-9,-3,-16,36,17,2,-3,0,0,0,0,5,-6,-4,-13,0,0,0,0,0,0,0,0,0,0,0,0,13,-1,3,-2};
constexpr int8_t f13_1[]={0,0,51,4,0,0,0,20,-10,6,-10,-5,-6,3,-9,-3,0,0,0,18,0,0,0,14,9,9,-1,-5,-10,2,-5,1};
constexpr int8_t f13_2[]={8,-4,3,3,-1,-7,-2,7,0,0,0,0,10,0,-2,-10,-3,-2,-1,0,1,-4,-8,1,0,0,0,0,-2,-13,6,11};
constexpr int8_t f13_3[]={6,18,-7,-2,-2,-4,-1,-1,0,-3,-3,2,-11,-2,-4,-16,3,5,1,-5,-2,0,-9,-2,2,9,-6,14,-2,2,-8,3};
constexpr int8_t f13_4[]={0,7,-4,7,-20,-3,-29,-2,-15,1,3,-10,-7,-9,-1,0,-27,10,51,16,0,-8,0,3,5,1,-10,13,0,1,0,-1};
constexpr int8_t f13_5[]={-8,5,0,4,3,2,-9,0,-26,-2,2,13,1,-1,0,0,1,1,21,7,-13,-2,-3,-2,-9,-5,0,6,-11,3,-6,-1};
constexpr int8_t f13_6[]={0,-27,8,0,-1,6,4,0,-3,10,-24,-2,3,0,13,-3,-3,15,-28,0,-2,4,-7,0,-4,4,-2,2,1,-2,26,-2};
constexpr int8_t f13_7[]={-1,-2,9,0,11,-4,-18,-2,0,0,-4,0,0,0,1,1,1,-4,-5,0,4,1,-2,0,0,0,2,0,0,0,-1,0};
inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
  if (g!=13) return raw;
  if (!((g==10||g==11||g==13||g==16))) return raw;
  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;
  [[maybe_unused]] const auto &p = memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=(uint8_t(a.x)), y=(uint8_t(a.y)), u=(spectra[0]), v=(spectra[1]), s=(a.ptr), N=(a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0), k=(uint8_t(a.kind));
  [[maybe_unused]] const int mass=(spectra[2]), occ=(spectra[3]);
  switch (g) {
  case 13: {
    const uint16_t q132=uint16_t((uint8_t(std::min(255u,unsigned(a.step)))));
    const uint16_t q133=uint16_t((uint8_t(std::min(255u,unsigned(a.nz)))));
    const uint16_t q137=uint16_t((a.ptr));
    const uint16_t q140=uint16_t((uint8_t(a.y)));
    const uint16_t q154=uint16_t(clip(std::min(x,y)));
    const uint16_t q158=uint16_t(clip(N-s));
    const uint16_t q160=uint16_t(clip(mass-occ));
    const uint16_t q167=uint16_t(clip(std::abs((x-1)*(v-1)-(y-1)*(u-1))));
    int d=0;
    d+=f13_0[(unsigned((q133<=6))<<0) | (unsigned((64*occ<50u*unsigned(mass+1)))<<1) | (unsigned((q140<=4))<<2) | (unsigned((q137<=6))<<3) | (unsigned((q137<=3))<<4)];
    d+=f13_1[(unsigned((64*(x*x+y*y)<int64_t(43)*(int64_t(u)*u+int64_t(v)*v+1)))<<0) | (unsigned((64*occ<44u*unsigned(mass+1)))<<1) | (unsigned((q154<=1))<<2) | (unsigned((q160<=11))<<3) | (unsigned((q167<=3))<<4)];
    d+=f13_2[(unsigned((q158<=9))<<0) | (unsigned((c<=556))<<1) | (unsigned((64*occ<36u*unsigned(mass+1)))<<2) | (unsigned((64*occ<18u*unsigned(mass+1)))<<3) | (unsigned((q132<=1))<<4)];
    d+=f13_3[(unsigned((q167<=3))<<0) | (unsigned((q133<=4))<<1) | (unsigned((q137<=6))<<2) | (unsigned((c<=556))<<3) | (unsigned((q154<=1))<<4)];
    if (shortPath) return finish(raw,d);
    d+=f13_4[(unsigned((64*s<35u*unsigned(N+1)))<<0) | (unsigned((q154<=1))<<1) | (unsigned((q137<=6))<<2) | (unsigned((64*occ<44u*unsigned(mass+1)))<<3) | (unsigned((64*(x*x+y*y)<int64_t(24)*(int64_t(u)*u+int64_t(v)*v+1)))<<4)];
    d+=f13_5[(unsigned((64*s<35u*unsigned(N+1)))<<0) | (unsigned((q167<=3))<<1) | (unsigned((q137<=6))<<2) | (unsigned((64*occ<36u*unsigned(mass+1)))<<3) | (unsigned((c<=556))<<4)];
    d+=f13_6[(unsigned((q137<=2))<<0) | (unsigned((q132<=1))<<1) | (unsigned((c<=556))<<2) | (unsigned((q167<=3))<<3) | (unsigned((64*occ<36u*unsigned(mass+1)))<<4)];
    d+=f13_7[(unsigned((q158<=9))<<0) | (unsigned((q137<=3))<<1) | (unsigned((q167<=3))<<2) | (unsigned((q137<=2))<<3) | (unsigned((c<=590))<<4)];
    return finish(raw,d);
  }
  default:return raw;
  }
}
} // namespace e10
#else
#error "Unknown ST1 method/scope pair"
#endif
