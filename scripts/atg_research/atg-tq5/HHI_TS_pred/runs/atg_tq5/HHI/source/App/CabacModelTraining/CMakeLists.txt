# The trainer is independent of the profile used by the codec. Compile the
# three instrumented translation units only on explicit request.
set(atg_common "${CMAKE_SOURCE_DIR}/source/Lib/CommonLib")
set(atg_dec "${CMAKE_SOURCE_DIR}/source/Lib/DecoderLib")
set(atg_app "${CMAKE_SOURCE_DIR}/source/App/DecoderApp")
set(schema "CMTrace-v1")
foreach(name E10Models.inl E10Probability.h Contexts.h ContextModelling.cpp
             ../DecoderLib/CABACReader.cpp ../DecoderLib/BinDecoder.cpp)
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${atg_common}/${name}")
  file(READ "${atg_common}/${name}" text)
  string(REPLACE "\r\n" "\n" text "${text}")
  string(SHA256 digest "${text}")
  string(APPEND schema "${digest}")
endforeach()
string(SHA256 schema "${schema}")
string(SUBSTRING "${schema}" 0 16 schema)
add_executable(CabacModelTraining main.cpp Model.cpp Training.cpp Trace.cpp Zero.cpp)
target_include_directories(CabacModelTraining PRIVATE "${atg_common}")
target_compile_definitions(CabacModelTraining PRIVATE CM_TRAINER=1 CM_SCHEMA=0x${schema}ULL)

add_executable(CabacModelCollect EXCLUDE_FROM_ALL Collect.cpp Capture.cpp
  "${atg_app}/DecApp.cpp" "${atg_app}/DecAppCfg.cpp"
  "${atg_dec}/BinDecoder.cpp" "${atg_dec}/CABACReader.cpp" "${atg_common}/Contexts.cpp")
target_compile_definitions(CabacModelCollect PRIVATE CM_COLLECT=1 CM_SCHEMA=0x${schema}ULL)
target_include_directories(CabacModelCollect PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${atg_app}" "${PATH_TO_DIRECTORY_ROOT_SADL}")
target_link_libraries(CabacModelCollect PRIVATE CommonLib DecoderLib Utilities)
set_target_properties(CabacModelTraining CabacModelCollect PROPERTIES FOLDER app)
