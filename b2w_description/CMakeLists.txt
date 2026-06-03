cmake_minimum_required(VERSION 3.5)
project(b2w_description)

find_package(ament_cmake REQUIRED)

foreach(dir config launch meshes urdf xacro)
  install(DIRECTORY ${dir}/
    DESTINATION share/${PROJECT_NAME}/${dir})
endforeach()

ament_package()
