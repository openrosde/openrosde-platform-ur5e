cmake_minimum_required(VERSION 3.10)
project(openrosde_ur5e_launch)

find_package(ament_cmake REQUIRED)

# Install the launch files, the robot description, and the settings of MoveIt and RViz.
install(DIRECTORY config launch urdf
  DESTINATION share/${PROJECT_NAME}
)

# Install the SRDFs and the calibration of the 'openrosde_ur5e_launch' package of ROS 1, so that one copy serves both ROS.
install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/../../../../ros1/ur5e_catkin_ws/src/openrosde_ur5e_launch/config/ur5e
  DESTINATION share/${PROJECT_NAME}/config
)

ament_package()
