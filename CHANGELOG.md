# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- The tests run the example behavior on ROS 1 and ROS 2 in Gazebo and check that the robot follows each move, and that it stops when the behavior stops (#15).
- The robot takes part in the benchmark of OpenRoSDE on ROS 1 and ROS 2, which gives every robot the same missions in simulation, and the CI runs each mission once (#15).

### Changed

- The parameter `speed_scaling` of the example behavior sets the speed of the arm, 0.33 by default, which is the speed that Universal Robots gives to a motion of the joints (#15).

### Fixed

- On ROS 1, the example behavior moves the simulated arm again, which it drove at its top speed until its controllers gave up (#15).
- On ROS 1, the simulated arm holds its pose while its controllers start, and its joints no longer shake (#15).
- On ROS 1, the simulated arm no longer sags under its own weight, nor sinks while MoveIt Servo drives it (#15).

## [4.0.0] - 2026-12-31

Version 4 of the UR5e runs on ROS 2 beside ROS 1.
It goes with the core 4.0 of OpenRoSDE.
On ROS 1, it has moved a real UR5e, with planned motions and with the teleoperation.
On ROS 2 it is experimental, and has read the state of a real UR5e without moving it.
On a real arm, never use `controller_mode:=velocity` on ROS 1, since the arm keeps its last velocity when MoveIt Servo ends (#5), and never count on MoveIt Servo to stop the arm before an obstacle, on ROS 1 (#7) or on ROS 2 (#11).

### Added

- The platform `ur5e-ros2` runs the UR5e on ROS 2 Lyrical, with the driver, MoveIt, MoveIt Servo, Gazebo, a mock hardware, and a behavior of FlexBE, and stays experimental, since nobody has moved a real arm with it (#8).
- On ROS 2, the simulation runs without a screen, such as over SSH (#8).

### Changed

- **Breaking:** The platform on ROS 1 is now `ur5e-ros1`, and its workspace moves from `ros/` to `ros1/` (#8).
  Migration: update the core and this repository together, then run `bash ./SWITCH-ROBOT-PLATFORM.bash ur5e-ros1`, while the core still accepts the old name `ur5e` with a warning.
- Every command that moves the real arm has a warning beside it, and `README.md` says what has run on real hardware so far (#8).

### Removed

- **Breaking:** The Terminator layouts are gone, since `RUN-TMUX-SESSION.bash` opens the same terminals (#8).

### Fixed

- On ROS 1, the teleoperation stops the arm with its last command, where the arm went on for up to a second in the default mode and kept its last velocity in the velocity mode (#8).

## [3.1.0] - 2026-12-31

The first version of the UR5e in its own repository.
It goes with the core 3.1 of OpenRoSDE.
On the real arm, stop the teleoperation with care: the arm can go on for up to a second after the last command, and keeps its last velocity in the velocity mode, which the next version corrects.

### Added

- The platform `ur5e` runs the Universal Robots UR5e on ROS 1 Noetic, with its driver, MoveIt, MoveIt Servo, and Gazebo.

[Unreleased]: https://github.com/openrosde/openrosde-platform-ur5e/compare/v4.0.0...dev
[4.0.0]: https://github.com/openrosde/openrosde-platform-ur5e/compare/v3.1.0...v4.0.0
[3.1.0]: https://github.com/openrosde/openrosde-platform-ur5e/releases/tag/v3.1.0
