cmake_minimum_required(VERSION 3.16)
project(algorithm_performance_analysis CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

add_compile_options(-Wall -Wextra -Wpedantic)

include_directories(cpp/include)

add_executable(benchmark cpp/src/benchmark.cpp)
add_executable(test_algorithms cpp/tests/test_algorithms.cpp)

enable_testing()
add_test(NAME cpp_tests COMMAND test_algorithms)
