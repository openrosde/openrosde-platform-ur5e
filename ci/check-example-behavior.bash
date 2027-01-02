#!/bin/bash

################################################################################

# This script checks that the FlexBE example behavior of the UR5e moves the robot for several laps in Gazebo, on ROS 1 and on ROS 2, as part of the CI of OpenRoSDE.
# It starts 'ci/ur5e_behavior_check.launch' on ROS 1 or 'ci/ur5e_ros2_check.launch.xml' on ROS 2, the UR5e in Gazebo without a window with MoveIt, then runs the behavior with 'ci/check-simulated-behavior.py' of the core, which measures every motion.
# It starts nothing in a container that has a network, so that only the simulated robot can move.
# 'ci/check-no-motion.bash' of the core allows both launch files, since 'ci/allowed-simulation-launches.txt' names them.
#
# Usage: bash ./ci/check-example-behavior.bash [<laps>]
#
# <laps>: Times that the behavior goes through its motions.
#         Default value is '3'.

################################################################################

# Resolve the folder of the checks, and load what the checks in Gazebo share.
OPENROSDE_UR5E_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${OPENROSDE_CONTAINER_ROOT_DIR}/ci/simulation-functions.bash" || exit 1
openrosde-prepare-simulation

################################################################################

# Start the simulation in a process group of its own, then run the behavior against it.
echo "Starting the UR5e in Gazebo with MoveIt, with no network..."
if [ "${ROS_VERSION}" = "2" ]; then
  setsid ros2 launch "${OPENROSDE_UR5E_CI_DIR}/ur5e_ros2_check.launch.xml" environment:=gazebo < /dev/null > "${OPENROSDE_SIMULATION_LOG_FILE}" 2>&1 &
else
  setsid roslaunch -p "${OPENROSDE_SIMULATION_MASTER_PORT}" "${OPENROSDE_UR5E_CI_DIR}/ur5e_behavior_check.launch" < /dev/null > "${OPENROSDE_SIMULATION_LOG_FILE}" 2>&1 &
fi
OPENROSDE_SIMULATION_PID=$!
timeout 900 python3 "${OPENROSDE_CONTAINER_ROOT_DIR}/ci/check-simulated-behavior.py" openrosde_ur5e_flexbe_behaviors.ur5e_example_behavior_sm UR5eExampleBehaviorSM --laps "${1:-3}"
