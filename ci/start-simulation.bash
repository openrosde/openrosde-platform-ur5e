#!/bin/bash

################################################################################

# This script starts the simulated UR5e in Gazebo without a window, with MoveIt on ROS 1 or ROS 2, and ends with the simulation.
# 'ci/check-example-behavior.bash' and the benchmark of the core start it, each after 'openrosde-prepare-simulation' of the core has named the network of the simulation.
# It starts nothing in a container that has a network, so that only the simulated robot can move.
# 'ci/check-no-motion.bash' of the core allows both launch files, since 'ci/allowed-simulation-launches.txt' names them.
#
# Usage: bash ./ci/start-simulation.bash

################################################################################

# Resolve the folder of the checks, and refuse a container with a network.
OPENROSDE_UR5E_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${OPENROSDE_CONTAINER_ROOT_DIR}/ci/simulation-functions.bash" || exit 1
openrosde-refuse-network

# Replace this script with the simulation, so that a signal to one reaches the other.
if [ "${ROS_VERSION}" = "2" ]; then
  exec ros2 launch "${OPENROSDE_UR5E_CI_DIR}/ur5e_ros2_check.launch.xml" environment:=gazebo
fi
exec roslaunch -p "${OPENROSDE_SIMULATION_MASTER_PORT}" "${OPENROSDE_UR5E_CI_DIR}/ur5e_behavior_check.launch"
