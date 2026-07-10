cmake_minimum_required(VERSION 3.10.2 FATAL_ERROR)

project(avoid_wall)

find_package(ignition-transport11 QUIET REQUIRED OPTIONAL_COMPONENTS log)
set(IGN_TRANSPORT_VER ${ignition-transport11_VERSION_MAJOR})

include_directories(${CMAKE_BINARY_DIR})

add_executable(lidar_node lidar_node.cc)
target_link_libraries(lidar_node ignition-transport${IGN_TRANSPORT_VER}::core)


