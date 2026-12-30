cmake_minimum_required(VERSION 3.10)
project(openrosde_ur5e_teleop)

find_package(ament_cmake REQUIRED)

# Install the launch files and the settings of MoveIt Servo.
install(DIRECTORY config launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
