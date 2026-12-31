# openrosde_ur5e_behaviors

The `openrosde_ur5e_behaviors` directory contains the FlexBE behavior package for the Universal Robots UR5e platform on ROS 2.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Usage

Start the FlexBE behavior engine and WebUI:

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

The behavior moves the arm with MoveIt, so start the bringup and MoveIt first.

## Behaviors

| Behavior | Description |
| --- | --- |
| `UR5e Example Behavior` | Example looping arm dance between the `home` and `up` named configurations |

## External Resources

- FlexBE Behavior Engine: [https://github.com/FlexBE/flexbe_behavior_engine](https://github.com/FlexBE/flexbe_behavior_engine)
- FlexBE WebUI: [https://github.com/FlexBE/flexbe_webui](https://github.com/FlexBE/flexbe_webui)
