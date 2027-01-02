# Universal Robots UR5e on ROS 2

Platform-specific documentation for the [Universal Robots UR5e](https://www.universal-robots.com/products/ur5e/) on ROS 2 Lyrical Luth within OpenRoSDE, beside the platform `ur5e-ros1` of the same robot on ROS 1 Noetic, which [ur5e-ros1.md](ur5e-ros1.md) describes.
The robot itself, its network, its bootup, its setup, its shutdown, and its emergency button are the same on both, so that page describes them once.

> [!WARNING]
> **On ROS 2, this platform is experimental: it has run in Gazebo, on the mock hardware of its driver, and with URSim, the simulated controller of Universal Robots, and it has read the state of a real UR5e, but it has never moved one.**

## 🔗 External Resources

- Official documentation of the ROS packages: [https://docs.universal-robots.com/Universal_Robots_ROS_Documentation/](https://docs.universal-robots.com/Universal_Robots_ROS_Documentation/)
- Universal Robots ROS 2 Driver: [https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver](https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver)
- Universal Robots simulation in Gazebo: [https://github.com/UniversalRobots/Universal_Robots_ROS2_GZ_Simulation](https://github.com/UniversalRobots/Universal_Robots_ROS2_GZ_Simulation)
- URSim, the simulated controller: [https://hub.docker.com/r/universalrobots/ursim_e-series](https://hub.docker.com/r/universalrobots/ursim_e-series)
- MoveIt Servo: [https://github.com/moveit/moveit2/tree/main/moveit_ros/moveit_servo](https://github.com/moveit/moveit2/tree/main/moveit_ros/moveit_servo)
- ROS 2 in OpenRoSDE: [https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md](https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md)

## ⚙️ Platform Configuration

Clone this platform into `extensions/` of the core of OpenRoSDE, then switch to the platform on ROS 2:

```shell
git clone https://github.com/openrosde/openrosde-platform-ur5e.git extensions/openrosde-platform-ur5e
bash ./SWITCH-ROBOT-PLATFORM.bash ur5e-ros2
```

Set the IP address of the teach pendant of your robot in `.env.custom`, which the template leaves empty:

```shell
OPENROSDE_UR5E_TEACH_PENDANT_IP=<robot-ip>
```

| Item      | Value                                                                                                         |
| --------- | ------------------------------------------------------------------------------------------------------------- |
| Image     | `ur5e-ros2-devel`, built from `docker/ur5e-ros2-devel/Dockerfile` on `openrosde-base-ros2`                    |
| Workspace | `ros2/ur5e_colcon_ws/`, with `openrosde_ur5e_launch`, `openrosde_ur5e_teleop`, and `openrosde_ur5e_behaviors` |
| Panes     | `tmux/ur5e-ros2.panes`, in the layouts `default-gazebo` and `default-realworld`                               |
| Domain    | `OPENROSDE_ROS2_DOMAIN_ID=0`, which every machine of the session must share                                   |

The ROS 2 repositories release the driver, the description, and the simulation of Universal Robots for Lyrical, with MoveIt and MoveIt Servo, so the image installs them and the workspace builds none of them.

## 🔀 Name Changes

Both platforms start the same parts of the robot, and most topics keep their names.
These names change on ROS 2, so an application that uses one of them needs the new one:

| Name                                    | ROS 1                                                                          | ROS 2                                                                       |
| --------------------------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| Launch files of MoveIt and the teleop   | `ur5e_<part>_default_gazebo.launch` and `ur5e_<part>_default_realworld.launch` | `ur5e_<part>_default.launch.xml environment:=<environment>`                 |
| Launch file of RViz                     | `ur5e_rviz_default.launch`                                                     | `ur5e_rviz_default.launch.xml environment:=<environment>`                   |
| Trajectory controller of the real robot | `scaled_pos_joint_traj_controller`                                             | `joint_trajectory_controller`                                               |
| Trajectory controller in Gazebo         | `eff_joint_traj_controller`                                                    | `joint_trajectory_controller`                                               |
| Velocity controller                     | `joint_group_vel_controller`                                                   | `forward_velocity_controller`                                               |
| Controller of the joint states          | `joint_state_controller`                                                       | `joint_state_broadcaster`                                                   |
| Robot description                       | Parameter `/robot_description`                                                 | Topic `/robot_description`, a latched `std_msgs/msg/String`                 |
| SRDF                                    | Parameter `/robot_description_semantic`                                        | Topic `/robot_description_semantic`, a latched `std_msgs/msg/String`        |
| Action of MoveIt                        | `/move_group`                                                                  | `/move_group`, which upstream names `/move_action`                          |
| Twists of the teleop                    | `/servo_server/delta_twist_cmds`                                               | `/servo_server/delta_twist_cmds`, whose `header.frame_id` must name a frame |

## 🧩 Robot Description

The launch files load the robot description, the SRDF, the calibration, and the RViz layout from the ROS package that `OPENROSDE_UR5E_DESCRIPTION_PACKAGE` names, as on ROS 1, with the same files under the same names.
[Robot Description](ur5e-ros1.md#-robot-description) lists them.

- The xacro files of a setup call the macro `openrosde_ur5e` of `urdf/inc/ur5e_macro.xacro` of the ROS 2 package `openrosde_ur5e_launch`, with `environment` set to `gazebo` or `realworld`, then mount the devices of the setup on `tool0` or `world`.
- The SRDFs and the calibration of the default description come from the package of ROS 1, so one copy serves both ROS.

The default calibration holds the nominal kinematics of `ur_description`, so a setup replaces it with the calibration of its own robot, which this command only reads from the robot:

```shell
ros2 launch ur_calibration calibration_correction.launch.py robot_ip:=<robot-ip> target_filename:="${HOME}/ur5e_calibration.yaml"
```

## 🎮 Gazebo Simulation

Open the `tmux` session of the simulation, whose panes start the bringup, RViz, MoveIt, and MoveIt Servo, each after a key press:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-gazebo
```

Press `l` in each pane, which keeps the simulation on this machine, away from a real robot on the network.

Plan and execute a motion with the panel `MotionPlanning` of RViz, or send a goal to the action `/move_group`.

## 🧰 Mock Hardware

The driver also runs with no robot and no simulation, on joints that follow their commands at once, which suits a test of an application:

```shell
ros2 launch openrosde_ur5e_launch ur5e_bringup_default_realworld.launch.xml use_mock_hardware:=true robot_ip:=127.0.0.1
```

## 🤖 Real Robot

> [!WARNING]
> Nobody has moved a real UR5e with these steps yet, and only the driver and MoveIt have run beside one, without a motion.
> Stay beside the robot with the emergency stop button in your hand for its first motions, at a low speed set on the teach pendant.

> [!IMPORTANT]
> `ur5e_bringup_default_realworld.launch.xml` starts the driver in teach pendant mode, so the robot runs no program until an operator presses "Play" on the teach pendant.
> Pass `headless_mode:=true` only with a person standing by the robot, as [Headless Mode](ur5e-ros1.md#-headless-mode) explains.

1. Set up the robot, its network, and the program `external_control` as [Robot Setup](ur5e-ros1.md#️-robot-setup) describes.
2. Open the `tmux` session of the real robot, and start the bringup:

    ```shell
    bash ./RUN-TMUX-SESSION.bash "${USER}" default-realworld
    ```

3. Press the "Play" button on the teach pendant, then start RViz and MoveIt from their panes.

> [!CAUTION]
> Never start the teleoperation with a real arm on ROS 2 yet, as [Robot Teleoperation](#️-robot-teleoperation) explains.

## 🧪 Simulated Controller

URSim runs the software of the real controller, PolyScope, with a simulated arm behind it, so it tries the bringup of the real robot with no robot.
The bringup, MoveIt, and MoveIt Servo of `environment:=realworld` ran with PolyScope 5.26.3 in URSim, on a Docker network with no way out:

- A planned motion arrives, and a canceled one stops on its way.
- The arm stops when the program `external_control` stops, MoveIt cannot move it without that program, and it stays where it is once the program runs again.
- Nothing moves before the program runs, as before an operator presses "Play".
- The arm follows the commands of MoveIt Servo, and stops once they end.
- The arm stops within half a second when the driver ends, when its container is killed, or when its network goes away during a slow planned motion.
- The arm finishes its planned motion when MoveIt alone ends, since the driver already holds the whole trajectory, so closing the pane of MoveIt never stops the arm.

URSim has neither the weight and the friction of a real arm nor the safety settings of yours, so the warnings of [Real Robot](#-real-robot) stay as they are.

> [!CAUTION]
> The same launch files drive a real arm, so check that `robot_ip` is the address of URSim before you start them with `headless_mode:=true`.

## 🕹️ Robot Teleoperation

`ur5e_teleop_default.launch.xml` starts MoveIt Servo and the controller that it commands:

```shell
ros2 launch openrosde_ur5e_launch ur5e_teleop_default.launch.xml environment:=gazebo
```

- MoveIt Servo moves the tip of the planning group `manipulator`, `tool0` in the default SRDF, along the `geometry_msgs/msg/TwistStamped` commands that arrive on `/servo_server/delta_twist_cmds`, in m/s and rad/s.
- Each command names its frame in `header.frame_id`, such as `base_link` or `tool0`, and MoveIt Servo refuses a command without one.
- The arm stops when no command arrives for half a second.
- MoveIt Servo follows its first command once a joint has changed after its own start, so execute a motion with MoveIt first on the mock hardware, whose joints stand perfectly still.
- `controller_mode:=velocity` sends joint velocities to `forward_velocity_controller` instead of positions to `joint_trajectory_controller`, is still experimental, and only starts with `environment:=gazebo`.
- Let go of the input device before you start the program of the robot or a controller again, since MoveIt Servo keeps moving its target meanwhile, and the arm would jump to it.
- MoveIt and MoveIt Servo in trajectory mode share `joint_trajectory_controller`, so execute no planned motion while a teleop sends commands.

> [!CAUTION]
> Never drive a real arm with this teleoperation yet, since a real arm that follows slowly, such as at a low speed on the teach pendant, could move on after the operator lets go.
> MoveIt Servo on ROS 2 builds each command on its own last one and not on the joints of the arm, so a push of one second left the command 0.87 rad ahead of an arm that did not follow, as https://github.com/openrosde/openrosde-platform-ur5e/issues/4 describes.

> [!WARNING]
> `forward_velocity_controller` keeps its last velocity when MoveIt Servo ends or stops sending, so a real arm would move on until a limit or its emergency stop.
> `ur5e_teleop_default.launch.xml` refuses the velocity mode with `environment:=realworld` for this reason, so never start that controller on a real arm by another way.

## 📋 Launch Files Reference

The following launch files are available for the platform (package: `openrosde_ur5e_launch`):

| Launch File                                     | Description                                                                                                 |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `ur5e_bringup_default_gazebo.launch.xml`        | Universal Robots UR5e Gazebo simulation, with `gui:=false` for the server alone                             |
| `ur5e_bringup_default_realworld.launch.xml`     | Universal Robots UR5e driver, in teach pendant mode by default, with `use_mock_hardware:=true` for no robot |
| `ur5e_description_default_realworld.launch.xml` | Robot description adapter for the Universal Robots UR5e driver                                              |
| `ur5e_moveit_default.launch.xml`                | MoveIt motion planning, with `environment:=gazebo` or `environment:=realworld`                              |
| `ur5e_rviz_default.launch.xml`                  | RViz visualization, with `environment:=gazebo` or `environment:=realworld`                                  |
| `ur5e_teleop_default.launch.xml`                | MoveIt Servo on `/servo_server/delta_twist_cmds`, with `environment:=gazebo` or `environment:=realworld`    |

## 🧪 FlexBE Behavior

The `openrosde_ur5e_flexbe_behaviors` package provides an example behavior that loops the arm between the `home` and `up` SRDF named states using `SrdfStateToMoveit` of `openrosde_flexbe_states` of the core and `WaitState`.
Its parameter `speed_scaling` is the part of the top speed and acceleration of the joints that MoveIt uses, `0.33` by default, which is 1.04 rad/s, the default speed of a joint motion on a UR5e.
Set it to `0.1` in the panel of the behavior for a first motion on the real robot.

To start the FlexBE behavior engine and WebUI:

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

Start the bringup and MoveIt, then load the `UR5e Example Behavior` behavior in the WebUI and start it.

> [!WARNING]
> The behavior moves the arm as soon as it starts, and it has only run in the Gazebo simulation, so start it on the real robot only with a person standing by the arm.

## 🧪 Continuous Integration

- The CI of the core builds `ur5e-ros2-devel` on the base image of ROS 2 and tests the setup `ur5e-ros2`: it builds the colcon workspace, checks the robot model through `rosbridge`, and resolves every launch entry point of the panes, with the files that it includes and the programs that it runs.
- `ci/check-in-container.bash` then runs `ci/check-ros2-arm.bash` in the container with no network, which starts `ci/ur5e_ros2_check.launch.xml` with the arm in Gazebo without a window, then with the driver on its mock hardware.
- `ci/check-ros2-arm.py` checks in each the controllers, `/joint_states`, and `/robot_description`, plans and executes a motion through `/move_group`, drives the arm with a twist on `/servo_server/delta_twist_cmds`, checks that MoveIt Servo holds it at an obstacle of the planning scene, and switches between the two controllers of the teleop.
- `ci/check-ros2-teleop.py` checks, without starting any node, that the teleop launch file refuses the velocity mode with a real arm.
- It then runs `ci/check-example-behavior.bash`, which drives the robot for three laps of the example behavior in Gazebo, with MoveIt, and fails unless every motion moves it and a stop leaves it still.
