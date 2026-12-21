cmake_minimum_required(VERSION 3.20)
project(observe_hipars_planner LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

set(_observe_header "classical/include/observe/plugin.hpp")
if(NOT OBSERVE_ROOT)
    foreach(_candidate
            "${CMAKE_CURRENT_LIST_DIR}/../.venv/lib/python3.14/site-packages/quarc_observe"
            "${CMAKE_CURRENT_LIST_DIR}/../../quarc_observe"
            "${CMAKE_CURRENT_LIST_DIR}/..")
        get_filename_component(_candidate "${_candidate}" ABSOLUTE)
        if(EXISTS "${_candidate}/${_observe_header}")
            set(OBSERVE_ROOT "${_candidate}")
            break()
        endif()
    endforeach()
endif()

if(NOT EXISTS "${OBSERVE_ROOT}/${_observe_header}")
    message(FATAL_ERROR
        "no Observe headers under ${OBSERVE_ROOT}/classical/include.\n"
        "Pass -DOBSERVE_ROOT=<quarc_observe root>.")
endif()

if(NOT EXISTS "${CMAKE_CURRENT_LIST_DIR}/generated/hipars_params.hpp")
    message(FATAL_ERROR
        "generated/hipars_params.hpp is missing. Run: python hipars_plugin/params.py")
endif()

find_package(OpenMP)

add_library(hipars_planner SHARED
    plugin.cpp
    sortParallel.cpp
)
set_target_properties(hipars_planner PROPERTIES SUFFIX ".so")
target_compile_definitions(hipars_planner PRIVATE COMPILED_AS_EXECUTABLE)
target_compile_options(hipars_planner PRIVATE -O3)
target_include_directories(hipars_planner PRIVATE
    "${OBSERVE_ROOT}/classical/include"
    "${OBSERVE_ROOT}/classical/third_party"
    "${CMAKE_CURRENT_LIST_DIR}/generated"
    "${CMAKE_CURRENT_LIST_DIR}"
)
if(OpenMP_CXX_FOUND)
    target_link_libraries(hipars_planner PRIVATE OpenMP::OpenMP_CXX)
endif()
