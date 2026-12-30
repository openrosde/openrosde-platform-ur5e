# openrosde_ur5e_teleop

The `openrosde_ur5e_teleop` package provides the launch file and the settings for teleoperating a Universal Robots UR5e through MoveIt Servo on ROS 2, beside the package of the same name in `ros1/ur5e_catkin_ws/` for ROS 1.
MoveIt Servo listens for `geometry_msgs/msg/TwistStamped` commands on `/servo_server/delta_twist_cmds`, which any input device or application of a setup publishes.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Launch File

`ur5e_teleop.launch.xml` starts MoveIt Servo, selects the twists among its commands, and starts the controller that `controller_mode` names.
It starts no input bridge, since the input devices belong to a setup, and no driver, since `openrosde_ur5e_launch` starts it.
Start it through `ur5e_teleop_default.launch.xml` of `openrosde_ur5e_launch`, which gives it the model of the robot:

```shell
ros2 launch openrosde_ur5e_launch ur5e_teleop_default.launch.xml environment:=gazebo
```

| Argument                    | Content                                                                                                                             |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `controller_mode`           | `trajectory` for `joint_trajectory_controller`, the default, or `velocity` for `forward_velocity_controller`, which is experimental |
| `switch_controllers`        | `true` by default, to start the controller of `controller_mode` and stop the other                                                  |
| `servo_config_file`         | Settings of MoveIt Servo, `config/ur5e_moveit_servo.yaml` by default                                                                |
| `semantic_description_file` | SRDF of the robot                                                                                                                   |
| `kinematics_file`           | Kinematics solver of the planning group                                                                                             |
| `joint_limits_file`         | Limits of velocity and acceleration of the joints                                                                                   |
| `use_sim_time`              | `true` for the clock of a simulation, `false` by default                                                                            |

## Servo Commands

- Name the frame of each command in `header.frame_id`, such as `base_link` or `tool0`, which replaces the setting `robot_link_command_frame` of ROS 1.
- Give the velocities in m/s and rad/s, since `command_in_type` is `speed_units`.
- MoveIt Servo stops the arm when no command arrives for half a second, near a singularity, and near a collision.
- MoveIt Servo moves the tip of the planning group `manipulator` of the SRDF, which replaces the setting `ee_frame_name` of ROS 1.
