cmake_minimum_required(VERSION 3.25 FATAL_ERROR)
project(cpu_latency VERSION 0.0.1 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(opnic CONFIG REQUIRED)
find_package(OpenSSL REQUIRED)

add_executable(cpu_latency ${CMAKE_SOURCE_DIR}/cpu_side.cpp)
target_link_libraries(cpu_latency PRIVATE qm::opnic-cuda)
