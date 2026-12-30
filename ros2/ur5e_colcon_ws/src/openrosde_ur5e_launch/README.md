# openrosde_ur5e_launch

The `openrosde_ur5e_launch` package provides the launch files and the robot description of the Universal Robots UR5e platform on ROS 2, `ur5e-ros2`, beside the package of the same name in `ros1/ur5e_catkin_ws/` for the platform on ROS 1.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Gazebo Simulation

Recommended startup order:

```shell
ros2 launch openrosde_ur5e_launch ur5e_bringup_default_gazebo.launch.xml
ros2 launch openrosde_ur5e_launch ur5e_moveit_default.launch.xml environment:=gazebo
ros2 launch openrosde_ur5e_launch ur5e_rviz_default.launch.xml environment:=gazebo
ros2 launch openrosde_ur5e_launch ur5e_teleop_default.launch.xml environment:=gazebo
```

To start the same Gazebo stack in the `tmux` session of the platform:

```shell
bash ./RUN-TMUX-SESSION.bash #[docker-project] default-gazebo
```

## Real Robot

Recommended startup order:

```shell
ros2 launch openrosde_ur5e_launch ur5e_bringup_default_realworld.launch.xml
ros2 launch openrosde_ur5e_launch ur5e_moveit_default.launch.xml environment:=realworld
ros2 launch openrosde_ur5e_launch ur5e_rviz_default.launch.xml environment:=realworld
ros2 launch openrosde_ur5e_launch ur5e_teleop_default.launch.xml environment:=realworld
```

Notes:

- `ur5e_bringup_default_realworld.launch.xml` connects to `OPENROSDE_UR5E_TEACH_PENDANT_IP`, which `.env.custom` or the template of a setup sets.
- `ur5e_bringup_default_realworld.launch.xml` starts the driver in teach pendant mode by default, so an operator starts the program `external_control` on the teach pendant.
- `use_mock_hardware:=true` runs the driver with no robot, on joints that follow their commands at once.

## Launch Files

| Launch File                                     | Description                                                                                                 |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `ur5e_bringup_default_gazebo.launch.xml`        | Universal Robots UR5e Gazebo simulation, with `gui:=false` for the server alone                             |
| `ur5e_bringup_default_realworld.launch.xml`     | Universal Robots UR5e driver, in teach pendant mode by default, with `use_mock_hardware:=true` for no robot |
| `ur5e_description_default_realworld.launch.xml` | Robot description adapter for the Universal Robots UR5e driver                                              |
| `ur5e_moveit_default.launch.xml`                | MoveIt motion planning, with `environment:=gazebo` or `environment:=realworld`                              |
| `ur5e_rviz_default.launch.xml`                  | RViz visualization, with `environment:=gazebo` or `environment:=realworld`                                  |
| `ur5e_teleop_default.launch.xml`                | MoveIt Servo on `/servo_server/delta_twist_cmds`, with `environment:=gazebo` or `environment:=realworld`    |

The package installs the SRDFs and the calibration of the package of ROS 1, `config/ur5e/`, so one copy serves both ROS.
