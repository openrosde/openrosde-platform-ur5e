#!/bin/bash

# This script runs the checks of the UR5e platform inside the container of a setup, as part of the CI of OpenRoSDE.
# 'ci/run-extension-checks.bash' of the core runs it once the workspaces of the setup are built and sourced, in the container that 'ci/test-ros-workspaces.bash' disconnected from every network.
#
# Usage: bash ./ci/check-in-container.bash <robot-setup>
#
# <robot-setup>: The setup that the CI tests, which activates this platform, such as 'ur5e-ros1' or 'ur5e-ros2'.

################################################################################

# Resolve the folder of the checks.
OPENROSDE_UR5E_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check the plain UR5e in its default setups only, since a setup that mounts devices on it checks its own description, and run every check even when an earlier one fails.
OPENROSDE_UR5E_EXIT_CODE=0
case "$1" in
  ur5e-ros1)
    bash "${OPENROSDE_UR5E_CI_DIR}/check-gazebo.bash" || OPENROSDE_UR5E_EXIT_CODE=1
    bash "${OPENROSDE_UR5E_CI_DIR}/check-example-behavior.bash" || OPENROSDE_UR5E_EXIT_CODE=1
    ;;
  ur5e-ros2)
    bash "${OPENROSDE_UR5E_CI_DIR}/check-ros2-arm.bash" || OPENROSDE_UR5E_EXIT_CODE=1
    bash "${OPENROSDE_UR5E_CI_DIR}/check-example-behavior.bash" || OPENROSDE_UR5E_EXIT_CODE=1
    ;;
  *)
    echo "Skipping the check of the plain UR5e, since the setup '$1' is neither 'ur5e-ros1' nor 'ur5e-ros2', the default setups."
    ;;
esac
exit "${OPENROSDE_UR5E_EXIT_CODE}"
