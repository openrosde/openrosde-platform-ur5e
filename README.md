<p align="center">
  <a href="https://openrosde.org/">
    <img src="https://raw.githubusercontent.com/openrosde/.github/main/profile/assets/robots/ur5e.svg" alt="Silhouette of the UR5e" width="192" height="192">
  </a>
</p>

# OpenRoSDE Platform UR5e

The Universal Robots UR5e platform of [OpenRoSDE](https://github.com/openrosde/openrosde), read "Open Robotic SDE", the open-source Software Development Environment for collaborative robotics research maintained by [Coarobo GK](https://coarobo.com/).
It is an extension that OpenRoSDE finds by name once it is cloned into `extensions/openrosde-platform-ur5e/` of the core.
It runs on ROS 1 Noetic as `ur5e-ros1`, and on ROS 2 Lyrical as `ur5e-ros2`.

[![Test with OpenRoSDE](https://github.com/openrosde/openrosde-platform-ur5e/actions/workflows/test-with-openrosde.yml/badge.svg?branch=main)](https://github.com/openrosde/openrosde-platform-ur5e/actions/workflows/test-with-openrosde.yml)
[![ROS Noetic](https://img.shields.io/badge/ROS_Noetic-Framework-blue?logo=ros&logoColor=white)](http://wiki.ros.org/noetic)
[![ROS 2 Lyrical](https://img.shields.io/badge/ROS_2_Lyrical-Framework-blue?logo=ros&logoColor=white)](https://docs.ros.org/en/lyrical/)
[![Gazebo](https://img.shields.io/badge/Gazebo-Simulator-blue)](http://gazebosim.org/)
[![OpenRoSDE](https://img.shields.io/badge/OpenRoSDE-Platform-blue)](https://github.com/openrosde/openrosde)

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-green)](LICENSE)

## 🤖 Robot Platform

| Platform    | Robot                                                                    | ROS           | Documentation                                                          |
| ----------- | ------------------------------------------------------------------------ | ------------- | ---------------------------------------------------------------------- |
| `ur5e-ros1` | [Universal Robots UR5e](https://www.universal-robots.com/products/ur5e/) | ROS 1 Noetic  | [docs/robot-platforms/ur5e-ros1.md](docs/robot-platforms/ur5e-ros1.md) |
| `ur5e-ros2` | [Universal Robots UR5e](https://www.universal-robots.com/products/ur5e/) | ROS 2 Lyrical | [docs/robot-platforms/ur5e-ros2.md](docs/robot-platforms/ur5e-ros2.md) |

> [!WARNING]
> **On ROS 2, this platform is experimental: it has run in Gazebo, on the mock hardware of its driver, and with URSim, the simulated controller of Universal Robots, and it has read the state of a real UR5e, but it has never moved one.**
> On ROS 1, the current version has moved a real UR5e, with planned motions and with the teleoperation.

The platform is the plain robot as sold, fixed to `world`, with MoveIt, MoveIt Servo, and the Universal Robots ROS Driver, and nothing mounted on its tool flange.
A setup adds its grippers, cameras, and input devices from device extensions, and mounts them in a robot description package of its own, as [Robot Description](docs/robot-platforms/ur5e-ros1.md#-robot-description) describes.

## 🚀 Quick Start

1. Clone and set up the core of OpenRoSDE on the Ubuntu development machine, as its [Quick Start](https://github.com/openrosde/openrosde#-quick-start) describes:

    ```shell
    git clone https://github.com/openrosde/openrosde.git && cd openrosde/
    bash ./SETUP-DEVEL-MACHINE.bash
    ```

    Reboot the machine, or log out and in again, so that your account may use Docker, then go back into `openrosde/`.

2. Clone this platform into `extensions/` of the core:

    ```shell
    git clone https://github.com/openrosde/openrosde-platform-ur5e.git extensions/openrosde-platform-ur5e
    ```

3. Switch to the platform, which also clones the Git submodules of every extension and applies their patches, with `ur5e-ros2` in place of `ur5e-ros1` for ROS 2:

    ```shell
    bash ./SWITCH-ROBOT-PLATFORM.bash ur5e-ros1
    ```

4. Set the IP address of the teach pendant of your robot in `.env.custom`, which the template leaves empty:

    ```shell
    OPENROSDE_UR5E_TEACH_PENDANT_IP=<robot-ip>
    ```

5. Pull or build the Docker images, then run the container:

    ```shell
    bash ./BUILD-DOCKER-IMAGE.bash
    bash ./RUN-DOCKER-CONTAINER.bash
    ```

6. Inside the container, build the workspaces:

    ```shell
    openrosde-initialize-new-container
    ```

7. Exit the container (`Ctrl+d`) and open the `tmux` session of the platform, `default-gazebo` for the simulation or `default-realworld` for the real robot:

    ```shell
    bash ./RUN-TMUX-SESSION.bash "${USER}" default-gazebo
    ```

The core needs no change to find the platform, since `bash ./SWITCH-ROBOT-PLATFORM.bash` lists every platform of the cloned extensions.
Update the platform with `git -C extensions/openrosde-platform-ur5e pull`.

> [!IMPORTANT]
> The bringup of the real robot starts the driver in teach pendant mode on both ROS 1 and ROS 2, so the robot runs no program until an operator presses "Play" on the teach pendant.
> Pass `headless_mode:=true` only with a person standing by the robot, as [Headless Mode](docs/robot-platforms/ur5e-ros1.md#-headless-mode) explains.

## 📁 Directory Structure

| Path                                        | Content                                                                                                                                  |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `env/ur5e-ros1.env`                         | Default setup of the platform, which `bash ./SWITCH-ROBOT-PLATFORM.bash ur5e-ros1` copies to `.env.custom` of the core.                  |
| `env/ur5e-ros2.env`                         | Default setup of the platform on ROS 2.                                                                                                  |
| `docker/ur5e-ros1-devel/Dockerfile`         | Platform image `ur5e-ros1-devel`, built on the image `openrosde-base-ros1` of the core.                                                  |
| `docker/ur5e-ros2-devel/Dockerfile`         | Platform image `ur5e-ros2-devel`, built on the image `openrosde-base-ros2` of the core.                                                  |
| `docker/docker-compose-ur5e-ros1.yaml`      | Docker Compose overlay of the platform.                                                                                                  |
| `docker/docker-compose-ur5e-ros2.yaml`      | Docker Compose overlay of the platform on ROS 2.                                                                                         |
| `ros1/ur5e_catkin_ws/`                      | Catkin workspace with `openrosde_ur5e_launch`, `openrosde_ur5e_teleop`, and `openrosde_ur5e_behaviors`.                                  |
| `ros2/ur5e_colcon_ws/`                      | Colcon workspace with `openrosde_ur5e_launch`, `openrosde_ur5e_teleop`, and `openrosde_ur5e_behaviors`.                                  |
| `tmux/ur5e-ros1.panes`                      | Panes of the `tmux` sessions of the platform.                                                                                            |
| `tmux/ur5e-ros2.panes`                      | Panes of the `tmux` sessions of the platform on ROS 2.                                                                                   |
| `ci/`                                       | Checks of the plain UR5e in simulation, with its controllers and MoveIt Servo, which the CI runs in the container of each default setup. |
| `benchmark/`                                | Settings of the robot for the benchmark of OpenRoSDE, whose simulation `ci/start-simulation.bash` starts.                                |
| `docs/robot-platforms/ur5e-ros1.md`         | Documentation of the platform.                                                                                                           |
| `docs/robot-platforms/ur5e-ros2.md`         | Documentation of the platform on ROS 2, with the names that change.                                                                      |
| `.github/workflows/test-with-openrosde.yml` | Workflow that tests this platform with the core of OpenRoSDE, as [Continuous Integration](#-continuous-integration) describes.           |
| `LICENSE`                                   | Text of the Apache License 2.0.                                                                                                          |
| `NOTICE`                                    | MIT notice of the earlier code and notices of third-party software.                                                                      |

The layout is the one of the core, which the [Extensions](https://github.com/openrosde/openrosde/blob/dev/docs/extensions.md) guide of OpenRoSDE describes.

## 📖 Documentation

| Document                                                                                          | Description                                                             |
| ------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| [Robot Platforms / UR5e](docs/robot-platforms/ur5e-ros1.md)                                       | Universal Robots UR5e configuration, simulation, and operation          |
| [Robot Platforms / UR5e on ROS 2](docs/robot-platforms/ur5e-ros2.md)                              | Configuration, simulation, and operation on ROS 2                       |
| [`openrosde_ur5e_launch`](ros1/ur5e_catkin_ws/src/openrosde_ur5e_launch/README.md)                | Launch files and the robot description package contract of the platform |
| [`openrosde_ur5e_launch` on ROS 2](ros2/ur5e_colcon_ws/src/openrosde_ur5e_launch/README.md)       | Launch files of the platform on ROS 2                                   |
| [`openrosde_ur5e_teleop`](ros1/ur5e_catkin_ws/src/openrosde_ur5e_teleop/README.md)                | MoveIt Servo teleoperation on `/servo_server/delta_twist_cmds`          |
| [`openrosde_ur5e_teleop` on ROS 2](ros2/ur5e_colcon_ws/src/openrosde_ur5e_teleop/README.md)       | MoveIt Servo teleoperation on ROS 2                                     |
| [`openrosde_ur5e_behaviors`](ros1/ur5e_catkin_ws/src/openrosde_ur5e_behaviors/README.md)          | FlexBE behaviors of the platform                                        |
| [`openrosde_ur5e_behaviors` on ROS 2](ros2/ur5e_colcon_ws/src/openrosde_ur5e_behaviors/README.md) | FlexBE behaviors of the platform on ROS 2                               |
| [Basic Usage](https://github.com/openrosde/openrosde/blob/dev/docs/basic-usage.md)                | Full setup guide of the core of OpenRoSDE                               |
| [Extensions](https://github.com/openrosde/openrosde/blob/dev/docs/extensions.md)                  | How OpenRoSDE finds the files of a cloned extension and tests it        |
| [ROS 2](https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md)                             | How OpenRoSDE runs a platform on ROS 2 beside those on ROS 1            |

## 🧪 Continuous Integration

`.github/workflows/test-with-openrosde.yml` runs on every push to `dev` or `main`, on every pull request, and by hand (`workflow_dispatch`).
It calls the reusable workflow `extension.yml` of the core, `openrosde/openrosde/.github/workflows/extension.yml@dev` with `core-ref: dev`, which publishes nothing:

- It checks out the core on `dev` and clones the public extensions that `ci/extensions.repos` of the core pins.
- It checks out the commit under test in place of the pinned clone of this platform, so that a pull request from a fork is tested too.
- It tests only the setups that activate this platform, and builds the image of the platform locally on the published images of the core.
- It builds the workspaces in that image, then checks every launch entry point of the panes and runs `ci/check-in-container.bash` of this platform in a container with no network.
- It also checks that no script of the CI can move a robot, and that the meshes of the workspaces convert into valid GLB files.

The CI of the core of OpenRoSDE tests this platform at the commit that `ci/extensions.repos` of the core pins: it builds or reuses the images `ghcr.io/openrosde/ur5e-ros1-devel` and `ghcr.io/openrosde/ur5e-ros2-devel`, builds the workspaces in each, and checks every launch entry point of the panes.
It publishes the images as `dev` or `main` from those branches of the core, and under the tag of each release of the core.

In the container of the default setup `ur5e-ros1`, cut from every network, `ci/check-in-container.bash` starts the plain UR5e in Gazebo with `gzserver` alone and MoveIt Servo, checks its controllers, switches between two of them, and checks `/joint_states` and MoveIt Servo, which only the simulated arm feels.
In the container of `ur5e-ros2`, it starts the arm in Gazebo, then the driver on its mock hardware, and in each it plans and executes a motion with MoveIt, drives the arm with MoveIt Servo, and switches between two controllers.

## 🔗 External Resources

- OpenRoSDE: [https://github.com/openrosde/openrosde](https://github.com/openrosde/openrosde)
- OpenRoSDE website: [https://openrosde.org/](https://openrosde.org/)
- Coarobo GK: [https://coarobo.com/](https://coarobo.com/)
- Universal Robots UR5e: [https://www.universal-robots.com/products/ur5e/](https://www.universal-robots.com/products/ur5e/)

## 🐛 Reporting Issues

Please report any issue of this platform using the GitHub issue tracker: [https://github.com/openrosde/openrosde-platform-ur5e/issues](https://github.com/openrosde/openrosde-platform-ur5e/issues).
Report any issue of the scripts, the images, or the CI of OpenRoSDE in the issue tracker of the core: [https://github.com/openrosde/openrosde/issues](https://github.com/openrosde/openrosde/issues).

## 🤝 Contributing

- This repository uses explicit commit messages following the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification.
- Open pull requests into `dev`, where the workflow of [Continuous Integration](#-continuous-integration) tests them with the core.
- [`AGENTS.md`](AGENTS.md) holds the rules of this repository, for people and AI agents alike.
- This repository follows the conventions of the core, which [https://github.com/openrosde/openrosde/blob/dev/AGENTS.md](https://github.com/openrosde/openrosde/blob/dev/AGENTS.md) and [https://github.com/openrosde/openrosde/blob/dev/CONTRIBUTING.md](https://github.com/openrosde/openrosde/blob/dev/CONTRIBUTING.md) describe.
- The contributing guide of the organization applies to this repository, which has none of its own: [https://github.com/openrosde/.github/blob/main/CONTRIBUTING.md](https://github.com/openrosde/.github/blob/main/CONTRIBUTING.md).
- Report a security vulnerability privately, as the security policy of the organization describes: [https://github.com/openrosde/.github/blob/main/SECURITY.md](https://github.com/openrosde/.github/blob/main/SECURITY.md).

## 👥 Authors & Acknowledgment

OpenRoSDE is maintained by [Coarobo GK](https://coarobo.com/).
Its maintainers, authors, and contributors are listed in the README of the core: [https://github.com/openrosde/openrosde#-authors--acknowledgment](https://github.com/openrosde/openrosde#-authors--acknowledgment).

## 🕰️ History

The files of this platform come from the SDE, the predecessor of OpenRoSDE archived at [https://gitlab.com/coarobo/SDE](https://gitlab.com/coarobo/SDE), at commit [`041d164`](https://gitlab.com/coarobo/SDE/-/commit/041d164201db41ac35db5efd7889e6424a84deca) of `dev`, where their earlier history lives.
They were made plain on import: the robot description, the SRDFs, the calibration, the RViz layout, the teleoperation, the image, and the layouts of this repository describe the robot as sold, with no device of a particular installation.

## ⚖️ License

```
Copyright 2019 Coarobo GK

Licensed under the Apache License, Version 2.0
```

See [`LICENSE`](LICENSE) for the license, and [`NOTICE`](NOTICE) for the MIT notice of the earlier code and the notices of third-party software.

## 📜 Third-Party Software

This repository holds one file of third-party code, the default kinematics of the Universal Robots UR5e, copied from `ur_description`.
The images `ur5e-ros1-devel` and `ur5e-ros2-devel` bring the third-party software below, each under its own license, as [`NOTICE`](NOTICE) records.

| Component                                                                                                                                                 | Source                                                                                                                                                                           | License                                                                                                                                             |
| --------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Default kinematics of `ur_description`, in `openrosde_ur5e_launch/config/ur5e/ur5e_calibration.yaml`                                                      | `ur_description` 1.5.0 of https://github.com/ros-industrial/universal_robot                                                                                                      | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html) (ROS-Industrial)                                                                        |
| Universal Robots ROS Driver: `ur_robot_driver` and `ur_calibration`                                                                                       | Debian packages `ros-noetic-ur-robot-driver` and `ros-noetic-ur-calibration` of the image `ur5e-ros1-devel`, from https://github.com/UniversalRobots/Universal_Robots_ROS_Driver | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html), with parts under BSD-2-Clause and Zlib                                                     |
| ROS-Industrial Universal Robot: `ur_description`, `ur_gazebo`, and `ur5e_moveit_config`                                                                   | Debian package `ros-noetic-universal-robots` of the image `ur5e-ros1-devel`, from https://github.com/ros-industrial/universal_robot                                              | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html), and the terms of Universal Robots A/S for some meshes                                  |
| Universal Robots packages for ROS 2: `ur_robot_driver`, `ur_controllers`, `ur_calibration`, `ur_client_library`, `ur_description`, and `ur_simulation_gz` | Debian packages `ros-lyrical-ur-*` of the image `ur5e-ros2-devel`, from https://github.com/UniversalRobots                                                                       | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html), with `ur_client_library` under [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| ROS Noetic, Gazebo, MoveIt, FlexBE, and the other packages of the image `openrosde-base-ros1`                                                             | The core of OpenRoSDE, https://github.com/openrosde/openrosde                                                                                                                    | Per upstream, such as BSD, Apache-2.0, or MIT                                                                                                       |
| ROS 2 Lyrical, Gazebo, MoveIt, `ros2_control`, and the other packages of the image `openrosde-base-ros2`                                                  | The core of OpenRoSDE, https://github.com/openrosde/openrosde, and the ROS 2 repositories                                                                                        | Per upstream, such as BSD, Apache-2.0, or MIT                                                                                                       |
