# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

[Unreleased]: https://github.com/openrosde/openrosde-platform-ur5e/commits/dev
