#!/bin/bash

# This script checks that the plain UR5e runs on ROS 2 with its controllers, MoveIt, and MoveIt Servo, as part of the CI of OpenRoSDE.
# It starts 'ci/ur5e_ros2_check.launch.xml' twice: with the arm in Gazebo without a window, then with the driver of the real robot on its mock hardware, whose joints follow their commands and which reaches no robot.
# The ROS client 'ci/check-ros2-arm.py' then checks the controllers, plans and executes a motion through '/move_group', drives the arm with a twist on '/servo_server/delta_twist_cmds', checks that MoveIt Servo holds it at an obstacle of the planning scene, and switches between two controllers.
# Before that, 'ci/check-ros2-teleop.py' checks that the teleop launch file refuses the velocity mode with a real arm, without starting any node.
# It starts nothing in a container with a network interface other than the loopback that is up, so that only the simulated arm can move, as in the container of the CI, which is disconnected from every network before any check runs.
# 'ci/check-no-motion.bash' of the core allows its launch file, since 'ci/allowed-simulation-launches.txt' names it.
#
# Usage: bash ./ci/check-ros2-arm.bash [timeout]
#
# [timeout]: Seconds that each step of the check may wait for the nodes.
#            Default value is '120'.

################################################################################

# Resolve the folder of the checks, and name the timeout.
OPENROSDE_UR5E_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENROSDE_UR5E_CHECK_TIMEOUT="$1"
if [ -z "${OPENROSDE_UR5E_CHECK_TIMEOUT}" ]; then
  OPENROSDE_UR5E_CHECK_TIMEOUT=120
fi

# Refuse to start any node while a network interface other than the loopback is up, whose flags carry 'IFF_UP' (0x1).
# An entry of '/sys/class/net/' without flags, such as 'bonding_masters', is no interface.
for OPENROSDE_UR5E_NETWORK_INTERFACE_DIR in /sys/class/net/*; do
  OPENROSDE_UR5E_NETWORK_INTERFACE="$(basename "${OPENROSDE_UR5E_NETWORK_INTERFACE_DIR}")"
  if [ "${OPENROSDE_UR5E_NETWORK_INTERFACE}" = "lo" ] || [ ! -f "${OPENROSDE_UR5E_NETWORK_INTERFACE_DIR}/flags" ]; then
    continue
  fi
  if (( $(cat "${OPENROSDE_UR5E_NETWORK_INTERFACE_DIR}/flags") & 0x1 )); then
    echo "Error: The network interface '${OPENROSDE_UR5E_NETWORK_INTERFACE}' is up, so this check starts no node: run it in a container without network, as the CI does."
    exit 1
  fi
done

################################################################################

# Keep the discovery of ROS 2 on the loopback, in a domain of its own, apart from the nodes that an earlier check of the job left.
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID=77
unset ROS_STATIC_PEERS

# Check the description of the platform itself, whatever package a setup names.
export OPENROSDE_UR5E_DESCRIPTION_PACKAGE=openrosde_ur5e_launch

# Start the arm of the given environment in a process group of its own, run the client against it, print the end of its log when the check failed, before the shutdown fills it, and stop every node of the launch file by stopping the group.
function openrosde-ur5e-check-environment () {
  local OPENROSDE_UR5E_ENVIRONMENT="$1"
  local OPENROSDE_UR5E_LAUNCH_LOG_FILE OPENROSDE_UR5E_LAUNCH_PID OPENROSDE_UR5E_WAITED_SECONDS
  local OPENROSDE_UR5E_CHECK_EXIT_CODE=0
  OPENROSDE_UR5E_LAUNCH_LOG_FILE="$(mktemp "/tmp/openrosde-ur5e-${OPENROSDE_UR5E_ENVIRONMENT}-XXXXXX.log")"
  shift
  setsid ros2 launch "${OPENROSDE_UR5E_CI_DIR}/ur5e_ros2_check.launch.xml" "environment:=${OPENROSDE_UR5E_ENVIRONMENT}" < /dev/null > "${OPENROSDE_UR5E_LAUNCH_LOG_FILE}" 2>&1 &
  OPENROSDE_UR5E_LAUNCH_PID=$!
  timeout "$((OPENROSDE_UR5E_CHECK_TIMEOUT * 3))" python3 "${OPENROSDE_UR5E_CI_DIR}/check-ros2-arm.py" --timeout "${OPENROSDE_UR5E_CHECK_TIMEOUT}" "$@" || OPENROSDE_UR5E_CHECK_EXIT_CODE=1
  if [ "${OPENROSDE_UR5E_CHECK_EXIT_CODE}" -ne 0 ]; then
    echo "End of the log of 'ci/ur5e_ros2_check.launch.xml' in '${OPENROSDE_UR5E_ENVIRONMENT}':"
    tail -n 80 "${OPENROSDE_UR5E_LAUNCH_LOG_FILE}"
  fi
  kill -INT -- "-${OPENROSDE_UR5E_LAUNCH_PID}" > /dev/null 2>&1
  for OPENROSDE_UR5E_WAITED_SECONDS in $(seq 1 30); do
    kill -0 -- "-${OPENROSDE_UR5E_LAUNCH_PID}" > /dev/null 2>&1 || break
    sleep 1
  done
  kill -KILL -- "-${OPENROSDE_UR5E_LAUNCH_PID}" > /dev/null 2>&1
  rm -f "${OPENROSDE_UR5E_LAUNCH_LOG_FILE}"
  return "${OPENROSDE_UR5E_CHECK_EXIT_CODE}"
}

################################################################################

# Check both environments, one after the other, since the controllers of both take the same names, and fail if any failed.
OPENROSDE_UR5E_EXIT_CODE=0
python3 "${OPENROSDE_UR5E_CI_DIR}/check-ros2-teleop.py" || OPENROSDE_UR5E_EXIT_CODE=1
echo "Starting the UR5e on ROS 2 in Gazebo, with no network..."
openrosde-ur5e-check-environment gazebo --use-sim-time || OPENROSDE_UR5E_EXIT_CODE=1
echo "Starting the driver of the UR5e on ROS 2 on its mock hardware, with no network..."
openrosde-ur5e-check-environment realworld || OPENROSDE_UR5E_EXIT_CODE=1
exit "${OPENROSDE_UR5E_EXIT_CODE}"
