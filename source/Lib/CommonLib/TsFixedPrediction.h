// Experimental out-of-band mode: encoder and decoder MUST use the same setting.
#pragma once
#include "CommonDef.h" // Loads TypeDef.h experiment defaults before testing macros.
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <cstdio>
#include <cerrno>

namespace TsFixedPrediction
{
constexpr int r16Axial      = 134;
constexpr int r16Rank2      = 135;
constexpr int r16SyntaxOnly = 136;
constexpr int r16QuantOnly  = 137;
constexpr int r16LumaOnly   = 138;
constexpr int r16ChromaOnly = 139;
constexpr int r16InterOnly  = 140;
constexpr int r16IntraOnly  = 141;
constexpr int r16IbcOnly    = 142;
constexpr int r16NonIbcOnly = 143;
constexpr int r16Pps32      = 144;
constexpr int r16MinimaxSparseMin = 145;
constexpr int r16PpsMinimaxReject = 146;
constexpr int r16PublicCount = r16PpsMinimaxReject - 132;
inline const char *r16Name(int number)
{
  static constexpr const char *names[] = {"r16_median", "r16_axial", "r16_rank2", "r16_median_syntax", "r16_median_quant",
                                          "r16_median_y", "r16_median_uv", "r16_median_inter", "r16_median_intra",
                                          "r16_median_ibc", "r16_median_nonibc", "r16_median_pps32",
                                          "r16_minimax_sparse_min", "r16_pps_minimax_reject"};
  return number >= 1 && number <= r16PublicCount ? names[number-1] : nullptr;
}
inline int r16Policy(const char *name)
{
  for (int i = 1; i <= r16PublicCount; ++i)
    if (!std::strcmp(name, r16Name(i))) { return 132+i; }
  return 0;
}
inline bool r16(int policy) { return policy >= 133 && policy <= r16PpsMinimaxReject; }

constexpr int r17Prefix = 147;
constexpr int r17SyntaxOnly = 148;
constexpr int r17QuantOnly = 149;
constexpr int r17Price = 150;
constexpr int r17PriceSyntaxOnly = 151;
constexpr int r17PriceQuantOnly = 152;
constexpr int r17Partition = 153;
constexpr int r17PartitionSyntaxOnly = 154;
constexpr int r17PartitionQuantOnly = 155;
inline bool r17(int m) { return m >= r17Prefix && m <= r17PartitionQuantOnly; }
inline bool r17PriceAware(int m) { return m >= r17Price && m <= r17PriceQuantOnly; }
inline bool r17Grouped(int m) { return m >= r17Partition && m <= r17PartitionQuantOnly; }
inline bool r17Syntax(int m) { return r17(m) && m != r17QuantOnly && m != r17PriceQuantOnly && m != r17PartitionQuantOnly; }
inline bool r17Quant(int m) { return r17(m) && m != r17SyntaxOnly && m != r17PriceSyntaxOnly && m != r17PartitionSyntaxOnly; }
inline const char *r17Name(int number)
{
  static constexpr const char *names[] = {"r17_prefix", "r17_syntax", "r17_quant",
                                          "r17_price", "r17_price_syntax", "r17_price_quant",
                                          "r17_partition", "r17_partition_syntax", "r17_partition_quant"};
  return number >= 1 && number <= 9 ? names[number - 1] : nullptr;
}
inline int r17Policy(const char *name)
{
  for (int i = 1; i <= 9; ++i)
    if (!std::strcmp(name, r17Name(i))) { return r17Prefix + i - 1; }
  return 0;
}

inline const char *r15Name(int m)
{
  static const char *const names[]={"r15_identity","r15_g_eq_k2","r15_g_eq_k3","r15_g_eq_k4",
    "r15_g_eq_k6","r15_n_eq_k2","r15_n_eq_k3","r15_n_eq_k4","r15_n_eq_k6",
    "r15_p_eq_k2","r15_p_eq_k3","r15_p_eq_k6","r15_d_eq_k2","r15_d_eq_k3",
    "r15_x_eq_k2","r15_x_eq_k3","r15_g_sp_k3","r15_n_sp_k3"};
  return m>=1 && m<=18 ? names[m-1] : nullptr;
}
inline int r15PublicMode(int policy) { return policy>=115 && policy<=132 ? policy-114 : 0; }
inline bool r15(int policy) { return r15PublicMode(policy)!=0; }
inline int r15Policy(const char *value)
{
  for(int m=1;m<=18;++m) { if(!std::strcmp(value,r15Name(m))) { return m+114; } }
  return 0;
}
inline const char *r14Name(int m)
{
  switch(m)
  {
  case 1: return "r14_g2_none_equal";
  case 2: return "r14_g4_none_equal";
  case 3: return "r14_g2_none_half";
  case 4: return "r14_g4_none_half";
  case 5: return "r14_g2_none_zero";
  case 6: return "r14_g4_none_zero";
  case 7: return "r14_fixed_near_only";
  case 8: return "r14_fixed_quarter";
  case 9: return "r14_fixed_threequarter";
  case 10: return "r14_g2_pair2_equal";
  case 11: return "r14_g4_pair2_equal";
  case 12: return "r14_g2_pair2_half";
  case 13: return "r14_g4_pair2_half";
  case 14: return "r14_g2_pair2_zero";
  case 15: return "r14_g4_pair2_zero";
  default: return nullptr;
  }
}
inline int r14PublicMode(int policy)
{ return policy>=100 && policy<=114 ? policy-99 : 0; }
inline bool r14(int policy) { return r14PublicMode(policy)!=0; }
inline int r14Policy(const char *value)
{
  for(int m=1;m<=15;++m)
    if(r14Name(m) && !std::strcmp(value,r14Name(m))) { return m+99; }
  return 0;
}
struct R14Config
{
  int publicMode=0,k=2,initialState=0,fixedR=0;
  bool pair=false,dynamic=false;
};
inline R14Config r14Config(int m)
{
  switch(m)
  {
  case 1: return {m,2,2,-1,false,true};
  case 2: return {m,4,4,-1,false,true};
  case 3: return {m,2,1,-1,false,true};
  case 4: return {m,4,2,-1,false,true};
  case 5: return {m,2,0,-1,false,true};
  case 6: return {m,4,0,-1,false,true};
  case 7: return {m,2,0,0,false,false};
  case 8: return {m,4,1,1,false,false};
  case 9: return {m,4,3,3,false,false};
  case 10: return {m,2,5,-1,true,true};
  case 11: return {m,4,9,-1,true,true};
  case 12: return {m,2,2,-1,true,true};
  case 13: return {m,4,4,-1,true,true};
  case 14: return {m,2,0,-1,true,true};
  case 15: return {m,4,0,-1,true,true};
  default: THROW("Invalid R14 compact-15-v1 public mode");
  }
}
inline int r14Output(const R14Config &config,int state)
{
  if(!config.dynamic) { return config.fixedR; }
  CHECK(state<0 || state>(config.pair?2*config.k+1:config.k),"Invalid R14 state");
  return config.pair ? state>>1 : state;
}
inline int r13PublicMode(int policy) { return policy>=98 && policy<=99 ? policy-97 : 0; }
inline bool r13(int policy) { return r13PublicMode(policy)!=0; }
inline const char *r13Name(int m)
{
  return m==1 ? "r13_keep_hit_uniform" : m==2 ? "r13_keep_hit_spatial" : nullptr;
}
inline int r13Policy(const char *value)
{
  for(int m=1;m<=2;++m) { if(!std::strcmp(value,r13Name(m))) { return m+97; } }
  return 0;
}
inline int r12PublicMode(int policy) { return policy>=86 && policy<=97 ? policy-85 : 0; }
inline bool r12(int policy) { return r12PublicMode(policy)!=0; }
inline const char *r12Name(int m)
{
  static const char *const names[]={nullptr,"r12_ci_near1","r12_r3_near1","r12_current_near1",
    "r12_loo_unstable_cf","r12_direct_first","r12_r3_near1_loo","r12_c_distance_raw",
    "r12_c_distance_fulltrim","r12_validation_distance","r12_validation_distance_tie",
    "r12_c_distance_softtrim","r12_c_and_validation_distance"};
  return m>=1 && m<=12 ? names[m] : nullptr;
}
inline int r12Policy(const char *name)
{
  for(int m=1;m<=12;++m) { if(!std::strcmp(name,r12Name(m))) { return m+85; } }
  return 0;
}
inline int r11PublicMode(int policy) { return policy>=78 && policy<=85 ? policy-77 : 0; }
inline bool r11(int policy) { return r11PublicMode(policy)!=0; }
inline const char *r11Name(int m)
{
  static const char *const names[]={nullptr,"r11_no_evidence_r3","r11_query_context_tie",
    "r11_same_cg_local8","r11_same_tu_local8","r11_add_native_current","r11_add_identity",
    "r11_no_evidence_query","r11_no_evidence_tu8"};
  return m>=1 && m<=8 ? names[m] : nullptr;
}
inline int r11Policy(const char *name)
{
  for(int m=1;m<=8;++m) { if(!std::strcmp(name,r11Name(m))) { return m+77; } }
  return 0;
}
inline bool r11StatsEnabled()
{
  static const bool enabled=std::getenv("TS_R11_STATS") && !std::strcmp(std::getenv("TS_R11_STATS"),"1");
  return enabled;
}
inline bool r11ObservedPolicy(int policy) { return r11(policy) || policy==13 || policy==66 || policy==73; }
inline int r10PublicMode(int policy) { return policy >= 71 && policy <= 77 ? policy-70 : 0; }
inline bool r10(int policy) { return r10PublicMode(policy)!=0; }
inline const char *r10Name(int m)
{
  static const char *const names[]={nullptr,"r10_expert_axis_A","r10_expert_p1_A","r10_integer_then_fractional",
    "r10_matched_state_weights","r10_delete_one_validation","r10_protected_mapping_expert","r10_axis_A_tiebreak"};
  return m>=1 && m<=7 ? names[m] : nullptr;
}
inline int r10Policy(const char *name)
{
  for(int m=1;m<=7;++m) { if(!std::strcmp(name,r10Name(m))) { return m+70; } }
  return 0;
}
inline bool r10CacheEnabled()
{
  static const bool enabled=[]() {
    const char *v=std::getenv("TS_R10_CACHE");
    CHECK(v && std::strcmp(v,"0") && std::strcmp(v,"1"),"TS_R10_CACHE must be 0 or 1");
    return v ? !std::strcmp(v,"1") : bool(JVET_BJUT_TS_R10_CACHE);
  }();
  return enabled;
}
inline int r9PublicMode(int policy) { return policy >= 58 && policy <= 70 ? policy - 57 : 0; }
inline bool r9(int policy) { return r9PublicMode(policy) != 0; }
inline bool r9Quant(int policy) { return r9PublicMode(policy) == 11 || r9PublicMode(policy) == 12; }
inline const char *r9Code(int m)
{
  static const char *const codes[]={"off","P10","P12","01","02F","02A","03","04","05","06I","06F","07D","07DU","08"};
  return m>=1 && m<=13?codes[m]:codes[0];
}
inline const char *r9Name(int m)
{
  static const char *const names[] = {nullptr,"r9_p10","r9_p12","r9_axis_sparse","r9_half_penalty",
    "r9_feature_penalty","r9_unit_risk","r9_protect_one","r9_joint_mapping","r9_expert_integer",
    "r9_expert_fractional","r9_quant_down","r9_quant_down_up","r9_axis_feature"};
  return m >= 1 && m <= 13 ? names[m] : nullptr;
}
inline int r9Policy(const char *name)
{
  for (int m=1;m<=13;++m) { if (!std::strcmp(name,r9Name(m))) { return m+57; } }
  return 0;
}
struct MagnitudeAction
{
  int predictor = -1; // -1 means native Current; k=0 for every legacy mode.
  int protect = 0;
  bool operator==(const MagnitudeAction &b) const { return predictor==b.predictor && protect==b.protect; }
  bool operator!=(const MagnitudeAction &b) const { return !(*this==b); }
};
// Public R8 numbers are deliberately distinct from internal dispatch IDs.
inline int r8PublicMode(int policy)
{
  // Append new policies: preserve every previously recorded internal ID.
  static const int ids[] = {1, 4, 8, 13, 15, 16, 17, 19, 2, 3, 5, 6, 7, 9, 10, 11, 12, 14, 18, 20, 21, 22, 23, 24};
  return policy >= 34 && policy <= 57 ? ids[policy - 34] : 0;
}
inline const char *r8Name(int publicMode)
{
  switch (publicMode)
  {
  case 1: return "r8_raw_sparse_max";
  case 2: return "r8_raw_sparse_mean";
  case 3: return "r8_raw_sparse_min";
  case 4: return "r8_guard_sparse_max";
  case 5: return "r8_guard_sparse_mean";
  case 6: return "r8_guard_sparse_min";
  case 7: return "r8_dense_nopred";
  case 8: return "r8_reject_nopred";
  case 9: return "r8_trim_cost";
  case 10: return "r8_trim_saving";
  case 11: return "r8_reject_sparse_max";
  case 12: return "r8_trim_sparse_max";
  case 13: return "r8_mixed_raw";
  case 14: return "r8_mixed_guard";
  case 15: return "r8_complete_raw";
  case 16: return "r8_complete_sparse_max";
  case 17: return "r8_minimax";
  case 18: return "r8_minimax_complete";
  case 19: return "r8_smoothed_dense";
  case 20: return "r8_smoothed_all_support";
  case 21: return "r8_dual_path";
  case 22: return "r8_causal_path";
  case 23: return "r8_r3_dual_quant";
  case 24: return "r8_raw_dual_quant";
  default: return nullptr;
  }
}
inline int r8Policy(const char *name)
{
  for (int p = 34; p <= 57; ++p)
    if (!std::strcmp(name, r8Name(r8PublicMode(p)))) { return p; }
  return 0;
}
inline bool r8(int policy) { return r8PublicMode(policy) != 0; }
inline bool r8DualQuant(int policy) { return r8PublicMode(policy) >= 23; }
inline const char *defaultName()
{
#if JVET_BJUT_TS_FIXED_PREDICTOR && JVET_BJUT_TS_FIXED_NOPRED
  return "nopred";
#elif JVET_BJUT_TS_FIXED_PREDICTOR && JVET_BJUT_TS_FIXED_GRADIENT
  return "gradient";
#elif JVET_BJUT_TS_FIXED_PREDICTOR && JVET_BJUT_TS_FIXED_DIRECTIONAL
  return "directional";
#else
  return JVET_BJUT_TS_R17_MODE ? r17Name(JVET_BJUT_TS_R17_MODE) :
         JVET_BJUT_TS_R16_MODE ? r16Name(JVET_BJUT_TS_R16_MODE) :
         JVET_BJUT_TS_R15_MODE ? r15Name(JVET_BJUT_TS_R15_MODE) :
         JVET_BJUT_TS_R14_MODE ? r14Name(JVET_BJUT_TS_R14_MODE) :
         JVET_BJUT_TS_R13_MODE ? r13Name(JVET_BJUT_TS_R13_MODE) :
         JVET_BJUT_TS_R12_MODE ? r12Name(JVET_BJUT_TS_R12_MODE) :
         JVET_BJUT_TS_R11_MODE ? r11Name(JVET_BJUT_TS_R11_MODE) :
         JVET_BJUT_TS_R10_MODE ? r10Name(JVET_BJUT_TS_R10_MODE) :
         JVET_BJUT_TS_R9_MODE ? r9Name(JVET_BJUT_TS_R9_MODE) :
         JVET_BJUT_TS_R8_MODE ? r8Name(JVET_BJUT_TS_R8_MODE) :
         JVET_BJUT_TS_R7_MODE == 1 ? "rate_raw" :
         JVET_BJUT_TS_R7_MODE == 2 ? "rate_guard" :
         JVET_BJUT_TS_R6_MODE == 1 ? "r6_dense_nopred" :
         JVET_BJUT_TS_R6_MODE == 2 ? "r6_reject_nopred" :
         JVET_BJUT_TS_R6_MODE == 3 ? "r6_trim_cost" :
         JVET_BJUT_TS_R6_MODE == 4 ? "r6_trim_saving" :
         JVET_BJUT_TS_R6_MODE == 5 ? "r6_sparse_max" :
         JVET_BJUT_TS_R6_MODE == 6 ? "r6_sparse_mean" :
         JVET_BJUT_TS_R6_MODE == 7 ? "r6_sparse_min" :
         JVET_BJUT_TS_R5_MODE == 1 ? "r5_margin_first" :
         JVET_BJUT_TS_R5_MODE == 2 ? "r5_current_veto" :
         JVET_BJUT_TS_R4_MODE == 1 ? "r4_identity_only" :
         JVET_BJUT_TS_R4_MODE == 2 ? "r4_magnitude_only" :
         JVET_BJUT_TS_R4_MODE == 3 ? "r4_guard_rescue" :
         JVET_BJUT_TS_R4_MODE == 4 ? "r4_directional_risk" :
         JVET_BJUT_TS_R4_MODE == 5 ? "r4_causal_models" :
         JVET_BJUT_TS_R4_MODE == 6 ? "r4_signed_plane" :
         JVET_BJUT_TS_R3_MODE == 1 ? "r3_risk_guard" :
         JVET_BJUT_TS_R3_MODE == 2 ? "r3_risk_guard_y" :
         JVET_BJUT_TS_R3_MODE == 3 ? "r3_cn_guard" :
         JVET_BJUT_TS_R3_MODE == 4 ? "r3_cn_guard_y" :
         JVET_BJUT_TS_R2_MODE == 1 ? "r2_modal" :
         JVET_BJUT_TS_R2_MODE == 2 ? "r2_risk" :
         JVET_BJUT_TS_R2_MODE == 3 ? "r2_cn_log" :
         JVET_BJUT_TS_R2_MODE == 4 ? "r2_cn_frac" :
         JVET_BJUT_TS_CONDITIONAL_MODE == 1 ? "q32" :
         JVET_BJUT_TS_CONDITIONAL_MODE == 2 ? "conf2" :
         JVET_BJUT_TS_CONDITIONAL_MODE == 3 ? "prev" :
         JVET_BJUT_TS_CONDITIONAL_MODE == 4 ? "ewma" :
         JVET_BJUT_TS_CONDITIONAL_MODE == 5 ? "q32_ewma" : "current";
#endif
}
inline const char *name()
{
#if JVET_BJUT_TS_FIXED_PREDICTOR
  static const char *value = []() {
    const char *v = std::getenv("TS_FIXED_PREDICTOR");
    if (!v) { return defaultName(); }
    if (std::strcmp(v, "current") && std::strcmp(v, "nopred") &&
        std::strcmp(v, "gradient") && std::strcmp(v, "directional") &&
        std::strcmp(v, "q32") && std::strcmp(v, "conf2") && std::strcmp(v, "prev") &&
        std::strcmp(v, "ewma") && std::strcmp(v, "q32_ewma") &&
        std::strcmp(v, "r2_modal") && std::strcmp(v, "r2_risk") &&
        std::strcmp(v, "r2_cn_log") && std::strcmp(v, "r2_cn_frac") &&
        std::strcmp(v, "r3_risk_guard") && std::strcmp(v, "r3_risk_guard_y") &&
        std::strcmp(v, "r3_cn_guard") && std::strcmp(v, "r3_cn_guard_y") &&
        std::strcmp(v, "r4_identity_only") && std::strcmp(v, "r4_magnitude_only") &&
        std::strcmp(v, "r4_guard_rescue") && std::strcmp(v, "r4_directional_risk") &&
        std::strcmp(v, "r4_causal_models") && std::strcmp(v, "r4_signed_plane") &&
        std::strcmp(v, "r5_margin_first") && std::strcmp(v, "r5_current_veto") &&
        std::strcmp(v, "r6_dense_nopred") && std::strcmp(v, "r6_reject_nopred") &&
        std::strcmp(v, "r6_trim_cost") && std::strcmp(v, "r6_trim_saving") &&
        std::strcmp(v, "r6_sparse_max") && std::strcmp(v, "r6_sparse_mean") && std::strcmp(v, "r6_sparse_min") &&
        std::strcmp(v, "rate_raw") && std::strcmp(v, "rate_guard") && !r8Policy(v) && !r9Policy(v) && !r10Policy(v) && !r11Policy(v) && !r12Policy(v) && !r13Policy(v) && !r14Policy(v) && !r15Policy(v) && !r16Policy(v) && !r17Policy(v))
    {
      std::fprintf(stderr, "Invalid TS_FIXED_PREDICTOR: %s\n", v);
      std::exit(EXIT_FAILURE);
    }
    return v;
  }();
  return value;
#else
  const char *v = std::getenv("TS_FIXED_PREDICTOR");
  if (v && std::strcmp(v, "current"))
  {
    std::fprintf(stderr, "TS experiment requested (%s), but TypeDef.h master is OFF\n", v);
    std::exit(EXIT_FAILURE);
  }
  return "current";
#endif
}
inline int mode()
{
  static const int value = !std::strcmp(name(), "nopred") ? 0 :
                          !std::strcmp(name(), "gradient") ? 2 :
                          !std::strcmp(name(), "directional") ? 3 :
                          !std::strcmp(name(), "q32") ? 4 :
                          !std::strcmp(name(), "conf2") ? 5 :
                          !std::strcmp(name(), "prev") ? 6 :
                          !std::strcmp(name(), "ewma") ? 7 :
                          !std::strcmp(name(), "q32_ewma") ? 8 :
                          !std::strcmp(name(), "r2_modal") ? 9 :
                          !std::strcmp(name(), "r2_risk") ? 10 :
                          !std::strcmp(name(), "r2_cn_log") ? 11 :
                          !std::strcmp(name(), "r2_cn_frac") ? 12 :
                          !std::strcmp(name(), "r3_risk_guard") ? 13 :
                          !std::strcmp(name(), "r3_risk_guard_y") ? 14 :
                          !std::strcmp(name(), "r3_cn_guard") ? 15 :
                          !std::strcmp(name(), "r3_cn_guard_y") ? 16 :
                          !std::strcmp(name(), "r4_identity_only") ? 17 :
                          !std::strcmp(name(), "r4_magnitude_only") ? 18 :
                          !std::strcmp(name(), "r4_guard_rescue") ? 19 :
                          !std::strcmp(name(), "r4_directional_risk") ? 20 :
                          !std::strcmp(name(), "r4_causal_models") ? 21 :
                          !std::strcmp(name(), "r4_signed_plane") ? 22 :
                          !std::strcmp(name(), "r5_margin_first") ? 23 :
                          !std::strcmp(name(), "r5_current_veto") ? 24 :
                          !std::strcmp(name(), "r6_dense_nopred") ? 25 :
                          !std::strcmp(name(), "r6_reject_nopred") ? 26 :
                          !std::strcmp(name(), "r6_trim_cost") ? 27 :
                          !std::strcmp(name(), "r6_trim_saving") ? 28 :
                          !std::strcmp(name(), "r6_sparse_max") ? 29 :
                          !std::strcmp(name(), "r6_sparse_mean") ? 30 :
                          !std::strcmp(name(), "r6_sparse_min") ? 31 :
                          !std::strcmp(name(), "rate_raw") ? 32 :
                          !std::strcmp(name(), "rate_guard") ? 33 :
                          r8Policy(name()) ? r8Policy(name()) : r9Policy(name()) ? r9Policy(name()) :
                          r10Policy(name()) ? r10Policy(name()) : r11Policy(name()) ? r11Policy(name()) :
                          r12Policy(name()) ? r12Policy(name()) : r13Policy(name()) ? r13Policy(name()) :
                          r14Policy(name()) ? r14Policy(name()) : r15Policy(name()) ? r15Policy(name()) :
                          r16Policy(name()) ? r16Policy(name()) : r17Policy(name()) ? r17Policy(name()) : 1;
  return value;
}
inline bool r15StatsEnabled()
{
  static const bool enabled=[]() {
    const char *v=std::getenv("TS_R15_STATS");
    CHECK(v && std::strcmp(v,"0") && std::strcmp(v,"1"),"TS_R15_STATS must be 0 or 1");
    return v ? !std::strcmp(v,"1") : bool(JVET_BJUT_TS_R15_STATS);
  }();
  return enabled;
}
struct R14Observation
{
  bool stats=false,trace=false;
  int detailLimit=64,poc=-1;
};
inline const R14Observation &r14Observation()
{
  static const R14Observation options=[]() {
    R14Observation o;
    const auto flag=[](const char *key) {
      const char *v=std::getenv(key);
      CHECK(v && std::strcmp(v,"0") && std::strcmp(v,"1"),"R14 observation flag must be 0 or 1");
      return v && !std::strcmp(v,"1");
    };
    const auto number=[](const char *key,int fallback,long maximum) {
      const char *v=std::getenv(key); if(!v) { return fallback; }
      char *end=nullptr; errno=0; const long n=std::strtol(v,&end,10);
      CHECK(errno || *v<'0' || *v>'9' || *end || n<0 || n>maximum,"Invalid R14 observation integer");
      return int(n);
    };
    o.stats=flag("TS_R14_STATS"); o.trace=flag("TS_R14_TRACE");
    o.detailLimit=number("TS_R14_DETAIL_LIMIT",64,1024);
    o.poc=number("TS_R14_POC",-1,2147483647L);
    CHECK((o.stats || o.trace) && !JVET_BJUT_TS_FIXED_PREDICTOR,"R14 observation requires master enabled");
    CHECK((o.stats || o.trace) && !r14(mode()),"R14 observation supports R14 trajectories only");
    return o;
  }();
  return options;
}
struct R13Observation
{
  bool stats=false,trace=false,diagnostic=false;
  int detailLimit=64,poc=-1,diagnosticMaxPoc=31,diagnosticComponent=-1;
};
inline bool r13ObservedPolicy(int policy)
{ return r13(policy) || policy==1 || policy==10 || policy==13 || policy==26; }
// Closed-loop component ablation for diagnosis, not a new R13 production mode.
// Both Encoder and Decoder must use the same scope; no extra mode bit is sent.
inline int r13DiagnosticScope()
{
  static const int scope=[]() {
    const char *value=std::getenv("TS_R13_DIAG_SCOPE");
    if(!value || !std::strcmp(value,"all")) { return 0; }
    if(!std::strcmp(value,"luma")) { return 1; }
    if(!std::strcmp(value,"chroma")) { return 2; }
    THROW("TS_R13_DIAG_SCOPE must be all, luma or chroma");
  }();
  return scope;
}
inline const R13Observation &r13Observation()
{
  static const R13Observation options=[]() {
    R13Observation o;
    const auto flag=[](const char *key) {
      const char *v=std::getenv(key);
      CHECK(v && std::strcmp(v,"0") && std::strcmp(v,"1"),"R13 observation flag must be 0 or 1");
      return v && !std::strcmp(v,"1");
    };
    const auto number=[](const char *key,int fallback,long maximum) {
      const char *v=std::getenv(key); if(!v) { return fallback; }
      char *end=nullptr; errno=0; const long n=std::strtol(v,&end,10);
      CHECK(errno || *v<'0' || *v>'9' || *end || n<0 || n>maximum,"Invalid R13 observation integer");
      return int(n);
    };
    o.stats=flag("TS_R13_STATS"); o.trace=flag("TS_R13_TRACE");
    o.diagnostic=flag("TS_R13_DIAG");
    o.detailLimit=number("TS_R13_DETAIL_LIMIT",64,1024);
    o.poc=number("TS_R13_POC",-1,2147483647L);
    o.diagnosticMaxPoc=number("TS_R13_DIAG_MAX_POC",31,4095);
    o.diagnosticComponent=number("TS_R13_DIAG_COMPONENT",-1,2);
    CHECK((o.stats || o.trace || o.diagnostic) && !JVET_BJUT_TS_FIXED_PREDICTOR,"R13 observation requires master enabled");
    CHECK((o.stats || o.trace || o.diagnostic) && !r13ObservedPolicy(mode()),"R13 observation requires Current/R2-2/R3-1/R6-2/R13");
    return o;
  }();
  return options;
}
struct R12Observation
{
  bool stats=false,trace=false;
  int modes[3]{},count=0,detailLimit=0;
};
inline const R12Observation &r12Observation()
{
  static const R12Observation options=[]() {
    R12Observation o;
    const auto flag=[](const char *key) {
      const char *v=std::getenv(key); CHECK(v && std::strcmp(v,"0") && std::strcmp(v,"1"),"R12 flag must be 0 or 1");
      return v && !std::strcmp(v,"1");
    };
    o.stats=flag("TS_R12_STATS"); o.trace=flag("TS_R12_TRACE");
    const char *list=std::getenv("TS_R12_SHADOW_MODES");
    if(list && *list)
    {
      CHECK(!o.stats,"TS_R12_SHADOW_MODES requires TS_R12_STATS=1");
      const char *p=list;
      while(*p)
      {
        CHECK(*p<'0' || *p>'9',"Invalid R12 shadow mode list");
        char *end=nullptr; const long m=std::strtol(p,&end,10);
        CHECK(m<1 || m>12 || o.count>=3,"R12 shadow requires 1..12, at most three modes");
        for(int i=0;i<o.count;++i) { CHECK(o.modes[i]==m,"Duplicate R12 shadow mode"); }
        o.modes[o.count++]=int(m);
        CHECK(*end && (*end!=',' || !end[1]),"Invalid R12 shadow separator"); p=*end?end+1:end;
      }
    }
    else if(o.stats) { o.modes[o.count++]=r12PublicMode(mode()); }
    const char *limit=std::getenv("TS_R12_DETAIL_LIMIT");
    if(limit && *limit)
    {
      char *end=nullptr; const long n=std::strtol(limit,&end,10);
      CHECK(*limit<'0' || *limit>'9' || *end || n<0 || n>1024,"R12 detail limit must be 0..1024");
      o.detailLimit=int(n); CHECK(o.detailLimit && !o.stats,"R12 detail requires statistics");
    }
    CHECK((o.stats || o.trace) && mode()!=73 && !r12(mode()),"R12 observation supports R10-3 or R12 trajectories only");
    return o;
  }();
  return options;
}
inline void announce()
{
  (void)name(); // Validate explicit requests even in master-OFF builds.
  const auto &r12Obs=r12Observation();
  (void)r12Obs; // Also validate options in master-OFF builds, without unused warnings.
  const auto &r13Obs=r13Observation();
  (void)r13Obs;
  CHECK(r13DiagnosticScope() && (!JVET_BJUT_TS_FIXED_PREDICTOR || !r13(mode())),
        "R13 component ablation requires an enabled R13 runtime");
  const auto &r14Obs=r14Observation();
  (void)r14Obs;
  CHECK(r15StatsEnabled() && (!JVET_BJUT_TS_FIXED_PREDICTOR || !r15(mode())),
        "R15 statistics require an enabled R15 runtime");
  CHECK(r10CacheEnabled() && !r10(mode()) && r9PublicMode(mode())!=9,
        "R10 exact cache requires R9-9 or R10-1..7; override TS_R10_CACHE=0 for other algorithms");
  const bool wantShadow = std::getenv("TS_RATE_SHADOW") && std::strcmp(std::getenv("TS_RATE_SHADOW"), "0");
  const bool wantSearch = std::getenv("TS_RATE_RDOQ_SHADOW") && std::strcmp(std::getenv("TS_RATE_RDOQ_SHADOW"), "0");
  CHECK((wantShadow || wantSearch) && !JVET_BJUT_TS_R7_SHADOW,
        "Rebuild with TypeDef.h JVET_BJUT_TS_R7_SHADOW=1 (legacy JVET_BJUT_TS_RATE_SHADOW=1)");
  CHECK((wantShadow || wantSearch) && mode() != 13, "Rate shadow requires unchanged r3_risk_guard");
#if JVET_BJUT_TS_FIXED_PREDICTOR
  std::printf("EXPERIMENT: TS_FIXED_PREDICTOR=%s; syntax=experimental-v1\n", name());
  std::printf("TS predictor default: %s; selection: %s\n", defaultName(),
              std::getenv("TS_FIXED_PREDICTOR") ? "environment override" : "TypeDef.h default");
  if (r17(mode()))
  {
    const auto revision = r17Grouped(mode()) ? "prefix-partition-v1" :
                          r17PriceAware(mode()) ? "prefix-prices-v1" : "prefix-bounds-v1";
    std::printf("TS R17 revision=%s; public=%d; runtime=%s; master=1; syntax=%d; RDOQ=%d; mode-bits=0\n",
                revision, mode() - r17Prefix + 1, name(), int(r17Syntax(mode())), int(r17Quant(mode())));
  }
  if (r16(mode()))
  {
    std::printf("TS R16 revision=spatial-support-v1; public=%d; runtime=%s; master=%d; mode-bits=0\n",
                mode() - 132, name(), JVET_BJUT_TS_FIXED_PREDICTOR);
    std::printf("TS R16 roles syntax=%s; RDOQ=%s\n",
                mode() == r16QuantOnly ? "current" : name(), mode() == r16SyntaxOnly ? "current" : name());
  }
  if (mode() >= 4 && mode() <= 8)
    std::printf("TS conditional revision=1; CU-QP<=32; confidence=2:1; decay=2; TU-local; integer-proxy\n");
  if (mode() >= 9 && mode() <= 12)
    std::printf("TS R2 revision=2; anchor=current; template=L,U,D,LL,UU; support>=3; decay=2; TU-local; virtual-init=I/CU-QP; canonical=current\n");
  if (mode() >= 13 && mode() <= 16)
    std::printf("TS R3 revision=R3-20260919-v1; anchor=current; guard=G-max-positive>0; recent=immediately-previous-CG; scope=%s; TU-local\n",
                mode() == 14 || mode() == 16 ? "Y-only" : "YUV");
  if (mode() >= 17 && mode() <= 22)
    std::printf("TS R4 revision=R4-20260920-v2; mode=%d; anchor=current; scope=YUV; TU-local; stateless; cost=syntax-proxy; signed-view=1\n", mode() - 16);
  if (mode() == 23 || mode() == 24)
    std::printf("TS R5 revision=R5-20260921-v1; mode=%d; anchor=current; parent=r3_risk_guard; scope=YUV; TU-local; stateless; cost=syntax-proxy; rule=%s\n",
                mode() - 22, mode() == 23 ? "max-H-then-G" : "Current-only-causal-veto");
  if (mode() >= 25 && mode() <= 31)
    std::printf("TS R6 revision=R6-20260923-v1; mode=%d; anchor=current; parent=r3_risk_guard; scope=YUV; TU-local; stateless; cost=syntax-proxy; n=nonzero-positions; tie=Current-identity-smallest; stats=stderr\n", mode() - 24);
  if (mode()==13 || mode()==14 || (mode()>=25 && mode()<=31))
  {
    const char *stats=std::getenv(mode()<=14?"TS_R3_STATS":"TS_R6_STATS");
    std::printf("TS R3/R6 exact-opt=%d; algorithm=unchanged; CG-local-Writer-remap; stats=%d; trace=%d; stats-default=off\n",
      JVET_BJUT_TS_R36_EXACT_OPT,int(stats && std::strcmp(stats,"0")),int(std::getenv("TS_COND_TRACE")!=nullptr));
  }
  if (mode() == 32 || mode() == 33)
  {
    std::printf("TS R7 experiment=R7-%d; parent=%s; runtime=%s; algorithm=RATE-20260924-v1\n",
                mode() - 31, mode() == 32 ? "R2-2" : "R3-1-YUV", name());
    // Retain legacy identity/schema for existing log readers and results.
    std::printf("TS RATE revision=RATE-20260924-v1; mode=%d; CG-entry-frozen-CABAC; full-regular-local-model; anchor=current\n", mode() - 31);
  }
  if (mode() == r16PpsMinimaxReject || r8PublicMode(mode()) == 11 || r8PublicMode(mode()) == 17)
    std::printf("TS R8 pair-exact=%d; parents=11,17; candidates=identical\n", JVET_BJUT_TS_R8_PAIR_EXACT_OPT);
  if (r8(mode()))
  {
    const int m = r8PublicMode(mode());
    std::printf("TS R8 revision=R8-DESIGN-20260925-v2; mode=%d; runtime=%s; anchor=current; scope=YUV; %s; n=nonzero-positions; stats=final-Writer-only\n", m, name(),
      m == 23 ? "integer-proxy-R3" : m == 21 || m == 22 ? "CG-entry-frozen-CABAC; dual-regular-path-model" :
      "CG-entry-frozen-CABAC; full-regular-local-model");
    if (m >= 21)
      std::printf("TS R8 extension=R8-ALL-20260926-v1; path=%s; owner-search=%s; search-stats=separate-from-final-Writer\n",
        m == 22 ? "TU-local-final-CG-weights" : m == 21 ? "fixed-1:1" : "parent",
        m >= 23 ? "paired-q0-q1-tie-q0" : "native");
  }
  if (wantShadow)
  {
    std::printf("TS R7 observation-only; parent=R3-1; actual-runtime=r3_risk_guard\n");
    std::printf("TS RATE shadow=RATE-20260924-v1; actual-decisions=R3-old; frozen-CG-context; no-bitstream-change\n");
  }
  if (r9(mode()))
    std::printf("TS R9 revision=R9-20260927-v1; mode=%d; runtime=%s; engineering=%s; anchor=current; scope=YUV; CG-entry-frozen-CF10; n=nonzero-positions; owner-search=%s\n",
      r9PublicMode(mode()),name(),r9Code(r9PublicMode(mode())),r9Quant(mode())?"q0-independent-D-U; reject-TU-CBF-changes; no-joint":"native");
  if (r10(mode()))
    std::printf("TS R10 revision=R10-20260928-v1; mode=%d; runtime=%s; anchor=current; parent=R9-9; scope=YUV; local-causal-validation; CG-entry-frozen-CF10\n",r10PublicMode(mode()),name());
  if (r10(mode()) || r9PublicMode(mode())==9)
    std::printf("TS R10 exact-cache=%d; observation=TS_R10_STATS(default-off); no-speed-claim\n",int(r10CacheEnabled()));
  if (r11(mode()))
    std::printf("TS R11 revision=R11-20260929-v1; mode=%d; runtime=%s; anchor=current; parent=R10-3; scope=YUV; radius=3; max-validation=8; no-cache; CG-entry-frozen-CF10\n",r11PublicMode(mode()),name());
  if (r12(mode()))
    std::printf("TS R12 revision=R12-POS-01; mode=%d; runtime=%s; anchor=current; parent=R10-3; scope=YUV; V0<=5; weights=22111; no-cache; CG-entry-frozen-CF10; exact-opt=%d\n",r12PublicMode(mode()),name(),JVET_BJUT_TS_R12_EXACT_OPT);
  if(r12Obs.stats || r12Obs.trace)
    std::printf("TS R12 observation=final-Writer; revision=R12-POS-01; trajectory=%s; shadows=%d; detail-limit=%d; trace=%d; no-decision-feedback\n",name(),r12Obs.count,r12Obs.detailLimit,int(r12Obs.trace));
  if(r13(mode()))
    std::printf("TS R13 revision=R13-KH-168-v1; mode=%d; runtime=%s; parent=R2-2; anchor=current; scope=YUV; rho=21/2; score-scale=168; weights=%s; min-n=3; guard=none; quant-search=native; stats=%d; trace=%d; stats-default=off\n",
      r13PublicMode(mode()),name(),r13PublicMode(mode())==1?"11111":"22111",int(r13Obs.stats),int(r13Obs.trace));
  if(r14(mode()))
  {
    const R14Config c=r14Config(r14PublicMode(mode()));
    std::printf("TS R14 revision=R14-NF-168-v3; numbering=compact-15-v1; mode=%d; runtime=%s; K=%d; update=%s; r0=%d; s0=%d; score-scale=168; target=TSRC-enabled-nonBDPCM; stats=%d; trace=%d; anchor=current; scope=YUV; TU-local; rho=21/2; grid=0..%d; min-n=3; feedback=integer-syntax; feedback-tie=cost-distance-larger-r; quant-search=native; stats-default=off\n",
      c.publicMode,name(),c.k,c.dynamic?(c.pair?"PAIR2":"NONE"):"fixed",
      r14Output(c,c.initialState),c.pair?c.initialState:-1,int(r14Obs.stats),int(r14Obs.trace),c.k);
    if(r14Obs.stats || r14Obs.trace)
      std::printf("TS R14 observation=final-Writer; revision=R14-NF-168-v3; numbering=compact-15-v1; trajectory=%s; detail-limit=%d; poc=%d; trace=%d; no-decision-feedback\n",
        name(),r14Obs.detailLimit,r14Obs.poc,int(r14Obs.trace));
  }
  if(r15(mode()))
    std::printf("TS R15 revision=R15-CODEC-v1; mapping=TS-MG-STATIC-FAST-v1; numbering=compact-18-v1; mode=%d; runtime=%s; engine=PREFIX; score=integer-syntax; target=TSRC-enabled-nonBDPCM; quant-search=map-up-to-1; stats=%d; stats-default=off; anchor=current; scope=YUV; state=none; mode-bits=0\n",
      r15PublicMode(mode()),name(),int(r15StatsEnabled()));
  if(r13Obs.stats || r13Obs.trace)
    std::printf("TS R13 observation=final-Writer; revision=R13-KH-168-v1; trajectory=%s; shadow-modes=1,2; detail-limit=%d; poc=%d; trace=%d; no-decision-feedback\n",
      name(),r13Obs.detailLimit,r13Obs.poc,int(r13Obs.trace));
  if(r13Obs.diagnostic)
    std::printf("TS R13 diagnosis=R13-DIAG-v1; trajectory=%s; final-Writer=fixed-q-same-CG-real-entry-context; shadow=current,uniform,spatial; max-poc=%d; poc=%d; component=%d; frac-scale=%d; no-decision-feedback\n",
      name(),r13Obs.diagnosticMaxPoc,r13Obs.poc,r13Obs.diagnosticComponent,1<<SCALE_BITS);
  if(r13(mode()) && r13DiagnosticScope())
    std::printf("TS R13 ablation=R13-COMPONENT-v1; scope=%s; changes-coding=1; decoder-must-match=1; not-formal-R13-result\n",
      r13DiagnosticScope()==1?"luma":"chroma");
  if (r11StatsEnabled() && r11ObservedPolicy(mode()))
    std::printf("TS R11 observation=final-Writer; trajectory=%s; shadow-modes=1..8; no-decision-feedback\n",name());
#endif
}
// Magnitudes are bounded by codec transform dynamic range. Use wider arithmetic
// for extrapolation/edge scores; the returned predictor stays within [min,max].
inline int predict(int mode, int x, int y, int l, int u, int d, int ll, int uu)
{
  const int hi = std::max(l, u), lo = std::min(l, u);
  if (mode == 0) { return 0; }
  if (mode == 2 && x > 0 && y > 0)
  {
    return int(std::max<long long>(lo, std::min<long long>(hi, (long long)l + u - d)));
  }
  if ((mode == 3 || mode == 5) && x >= 2 && y >= 2)
  {
    const auto eh = std::abs((long long)l - ll) + std::abs((long long)u - d);
    const auto ev = std::abs((long long)u - uu) + std::abs((long long)l - d);
    if (mode == 5 && (std::max(eh, ev) == 0 || std::max(eh, ev) < 2 * std::min(eh, ev)))
      return hi;
    return eh < ev ? l : ev < eh ? u : hi;
  }
  return hi;
}

inline bool r3Local(int mode) { return mode == 13 || mode == 14; }
inline bool r3Adaptive(int mode) { return mode == 15 || mode == 16; }
inline bool r3(int mode) { return r3Local(mode) || r3Adaptive(mode); }
inline bool r4(int mode) { return mode >= 17 && mode <= 22; }
inline bool r5(int mode) { return mode == 23 || mode == 24; }
inline bool r6(int mode) { return mode >= 25 && mode <= 31; }
inline bool rateMode(int mode) { return mode == 32 || mode == 33; }
inline bool needsTsRateContext(int mode) { return mode == r16MinimaxSparseMin || mode == r16PpsMinimaxReject || r12(mode) || r11(mode) || r10(mode) || r9(mode) || rateMode(mode) || (r8(mode) && r8PublicMode(mode) != 23); }
inline bool componentEnabled(int mode, bool luma) { return luma || (mode != 14 && mode != 16); }
inline bool equivalentPredictors(int a, int b) { return a == b || (a <= 1 && b <= 1); }
inline bool adaptive(int mode) { return (mode >= 6 && mode <= 8) || mode == 11 || mode == 12 || r3Adaptive(mode); }
inline int selectedMode(int mode, int qp, int64_t state, int64_t recentMargin = 0, bool luma = true)
{
  if (!componentEnabled(mode, luma)) { return 1; }
  if (r3Adaptive(mode)) { return state > 0 && recentMargin > 0 ? 0 : 1; }
  if (mode == 4) { return qp <= 32 ? 3 : 1; }
  if (mode == 11 || mode == 12) { return state > 0 ? 0 : 1; }
  if (adaptive(mode)) { return state > 0 && (mode != 8 || qp <= 32) ? 3 : 1; }
  return mode;
}
inline int64_t updateState(int mode, int64_t state, int64_t gain)
{
  if (mode == 6) { return gain; }
  const int64_t decay = state / 4; // C++ signed division truncates towards zero.
  const int64_t limit = int64_t(32767) << (mode == 12 ? SCALE_BITS : 0);
  return std::max(-limit, std::min(limit, state - decay + gain));
}
inline int remap(int a, int p) { return !a ? 0 : a == p ? 1 : a < p ? a + 1 : a; }
inline MagnitudeAction canonicalAction(int p, int k=0) { return p<=k+1 ? MagnitudeAction{0,0} : MagnitudeAction{p,k}; }
inline int remap(int a, MagnitudeAction action)
{
  const int p=action.predictor,k=action.protect;
  return p<=k+1 || a<=k ? a : a==p ? k+1 : a<p ? a+1 : a;
}
inline int inverseRemap(int a, MagnitudeAction action)
{
  const int p=action.predictor,k=action.protect;
  return p<=k+1 || a<=k ? a : a==k+1 ? p : a<=p ? a-1 : a;
}
// Integer proxy only; NOT TSRC bits. Final effectiveness is measured by closed-loop BD-rate.
inline int proxyCost(unsigned a)
{
  if (!a) { return 0; }
  int cost = 1;
  while (a >>= 1) { cost += 2; }
  return cost;
}
// Identical length to BitEstimatorBase::encodeRemAbsEP, including limited escape.
inline unsigned riceLength(unsigned value, unsigned rice, int dynamicRange)
{
  const unsigned cutoff = COEF_REMAIN_BIN_REDUCTION;
  if (value < (cutoff << rice)) { return (value >> rice) + 1 + rice; }
  const unsigned maxPrefix = 32 - cutoff - dynamicRange;
  const unsigned code = (value >> rice) - cutoff;
  if (code >= ((1u << maxPrefix) - 1)) { return cutoff + maxPrefix + dynamicRange; }
  unsigned prefix = 0;
  while (code > ((2u << prefix) - 2)) { ++prefix; }
  return cutoff + 2 * prefix + rice + 1;
}
inline int syntaxCost(unsigned level, unsigned rice, int dynamicRange)
{
  if (level < 2) { return int(level); }
  return 2 + (level >= 2) + (level >= 4) + (level >= 6) + (level >= 8) +
         (level >= 10 ? riceLength((level - 10) >> 1, rice, dynamicRange) : 0);
}
inline int localPredict(int mode, int current, const int *nonzero, int n, unsigned rice, int dynamicRange)
{
  if (n < 3) { return current; }
  if (mode == 9)
  {
    for (int i = 0; i < n; ++i)
    {
      int count = 0;
      for (int j = 0; j < n; ++j) { count += nonzero[i] == nonzero[j]; }
      if (2 * count > n) { return nonzero[i]; }
    }
    return current;
  }
  const auto cost = [&](int p) {
    int sum = 0;
    for (int i = 0; i < n; ++i) { sum += syntaxCost(remap(nonzero[i], p), rice, dynamicRange); }
    return sum;
  };
  int best = current <= 1 ? 0 : current, score = cost(best);
  int candidates[6] = {0};
  std::copy_n(nonzero, n, candidates + 1);
  std::sort(candidates, candidates + n + 1);
  for (int i = 0; i <= n; ++i)
  {
    const int p = candidates[i] <= 1 ? 0 : candidates[i];
    const int value = cost(p);
    if (value < score) { best = p; score = value; }
  }
  return best; // Strict comparison preserves Current, then identity, then smallest p ties.
}

struct LocalGuardResult
{
  int predictor, winner;
  int gain = 0, bestPositive = 0;
  int margin() const { return gain - bestPositive; }
};
// Fixed-candidate delete-one-contribution sensitivity, not cross-validation.
inline LocalGuardResult guardedLocalPredict(int current, const int *nonzero, int n, unsigned rice, int dynamicRange)
{
  LocalGuardResult result{current, current};
  if (n < 3) { return result; }
  result.winner = localPredict(10, current, nonzero, n, rice, dynamicRange);
  if (equivalentPredictors(current, result.winner)) { return result; }
  for (int i = 0; i < n; ++i)
  {
    const int contribution = syntaxCost(remap(nonzero[i], current), rice, dynamicRange) -
                             syntaxCost(remap(nonzero[i], result.winner), rice, dynamicRange);
    result.gain += contribution;
    result.bestPositive = std::max(result.bestPositive, contribution);
  }
  if (result.margin() > 0) { result.predictor = result.winner; }
  return result;
}
}
