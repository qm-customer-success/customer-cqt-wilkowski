cmake_minimum_required(VERSION 3.25 FATAL_ERROR)
project(gpu_latency VERSION 0.0.1 LANGUAGES C CXX CUDA)

# Opnic SDK requires C++20
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Enable CUDA language
enable_language(CUDA)

# Find CUDA toolkit
find_package(CUDAToolkit REQUIRED)

# Find opnic library and its OpenSSL dependency
find_package(opnic CONFIG REQUIRED)
find_package(OpenSSL REQUIRED)

#add the executable
add_executable(gpu_latency ${CMAKE_SOURCE_DIR}/gpu_side.cu)

# opnic applications on the gpu require this cuda compiler flag
target_compile_options(gpu_latency PRIVATE $<$<COMPILE_LANGUAGE:CUDA>:--expt-relaxed-constexpr>)

# indicate to Cuda to use the GPU architecture located on this machine ('native')
set_target_properties(gpu_latency PROPERTIES
    CUDA_ARCHITECTURES "native"
)

# link the application to the opnic SDK and cuda runtime
target_link_libraries(gpu_latency PRIVATE 
    qm::opnic-cuda 
    CUDA::cudart
)

