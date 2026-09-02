cmake_minimum_required(VERSION 3.20)
project(SubmarineTitansRecovered LANGUAGES CXX)

add_library(st_recovered OBJECT
    source/006E3510.cpp
    source/006E3810.cpp
    source/006E3970.cpp
    source/006E3A70.cpp
    source/006E3B50.cpp
    source/006E3BF0.cpp
    source/006E3DD0.cpp
    source/006E40E0.cpp
    source/006E41D0.cpp
    source/006E4370.cpp
    source/006E4480.cpp
    source/006E44E0.cpp
    source/006E4540.cpp
    source/006E45C0.cpp
    source/006E4650.cpp
    source/006E4D70.cpp
    source/006E4EE0.cpp
    source/006E4FC0.cpp
    source/006E51F0.cpp
    source/006E54B0.cpp
    source/006E5580.cpp
    source/006E5950.cpp
    source/006E5970.cpp
    source/006E5C70.cpp
    source/006E5D90.cpp
    source/006E5F00.cpp
)
target_include_directories(st_recovered PRIVATE include)
target_compile_features(st_recovered PRIVATE cxx_std_17)
if(MSVC)
    target_compile_options(st_recovered PRIVATE /Zp1)
else()
    target_compile_options(st_recovered PRIVATE -fms-extensions)
endif()

# This object target intentionally does not link yet. Imports, image-backed
# globals, library replacements, and unresolved indirect ABIs remain audited
# extraction boundaries rather than generated zero-filled implementations.
