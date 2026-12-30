#!/usr/bin/env python3

"""Check which controllers 'ur5e_teleop_default.launch.xml' takes on ROS 2, without starting any node.

It declares the arguments of the launch file as 'ros2 launch' does, and stops before the first include, and checks:
- that the simulated robot takes the modes 'trajectory' and 'velocity',
- that a real one takes 'trajectory' alone, since 'forward_velocity_controller' would keep the last velocity of the arm,
- and that the description package has its default when 'OPENROSDE_UR5E_DESCRIPTION_PACKAGE' is not set.

Usage: python3 ./ci/check-ros2-teleop.py
"""

import os
import sys

from ament_index_python.packages import get_package_share_directory
from launch import LaunchContext
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import AnyLaunchDescriptionSource

LAUNCH_FILE = os.path.join(get_package_share_directory("openrosde_ur5e_launch"), "launch", "ur5e_teleop_default.launch.xml")

# Whether each robot takes each mode.
EXPECTED = {("gazebo", "trajectory"): True, ("gazebo", "velocity"): True, ("realworld", "trajectory"): True, ("realworld", "velocity"): False}


def is_taken(environment, controller_mode):
    context = LaunchContext()
    context.launch_configurations.update(environment=environment, controller_mode=controller_mode)
    for entity in AnyLaunchDescriptionSource(LAUNCH_FILE).get_launch_description(context).entities:
        if isinstance(entity, IncludeLaunchDescription):
            return context.launch_configurations["description_package"] == "openrosde_ur5e_launch"
        try:
            entity.visit(context)
        except RuntimeError as error:
            print("  %s refuses '%s': %s" % (environment, controller_mode, error))
            return False
    raise LookupError("'%s' includes no launch file of MoveIt Servo." % LAUNCH_FILE)


def main():
    os.environ.pop("OPENROSDE_UR5E_DESCRIPTION_PACKAGE", None)
    failures = [case for case, is_expected in EXPECTED.items() if is_taken(*case) != is_expected]
    for environment, controller_mode in failures:
        print("Error: The teleop launch file takes or refuses '%s' wrongly with 'environment:=%s'." % (controller_mode, environment))
    if not failures:
        print("The teleop launch file takes the velocity mode in simulation alone.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
