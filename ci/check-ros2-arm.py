#!/usr/bin/env python3

"""Check the plain UR5e on ROS 2, as 'ci/check-ros2-arm.bash' starts it, in Gazebo or on the mock hardware of its driver, with no network.

It checks, with a timeout:
- that the controller manager runs 'joint_state_broadcaster' and 'joint_trajectory_controller', and holds 'forward_velocity_controller' stopped,
- that '/joint_states' carries the six joints of the arm, and that 'robot_description' reaches a client that comes late,
- that MoveIt plans and executes a motion of the group 'manipulator' through the action '/move_group',
- that a 'geometry_msgs/msg/TwistStamped' on '/servo_server/delta_twist_cmds' moves the arm in the frame that it names, and that the arm stops with the commands,
- that MoveIt Servo holds the arm at an obstacle that MoveIt takes on '/apply_planning_scene',
- and that it switches from the trajectory controller to 'forward_velocity_controller' and back, as a teleop in another mode would.

Usage: check-ros2-arm.py [--timeout <seconds>] [--use-sim-time]
"""

import argparse
import sys
import time

import rclpy
from controller_manager_msgs.srv import ListControllers
from controller_manager_msgs.srv import SwitchController
from geometry_msgs.msg import Pose
from geometry_msgs.msg import TwistStamped
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import CollisionObject
from moveit_msgs.msg import Constraints
from moveit_msgs.msg import JointConstraint
from moveit_msgs.msg import MoveItErrorCodes
from moveit_msgs.msg import PlanningScene
from moveit_msgs.msg import ServoStatus
from moveit_msgs.srv import ApplyPlanningScene
from rclpy.action import ActionClient
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy
from rclpy.qos import QoSProfile
from sensor_msgs.msg import JointState
from shape_msgs.msg import SolidPrimitive
from std_msgs.msg import String
from tf2_ros import Buffer
from tf2_ros import TransformException
from tf2_ros import TransformListener

# A pose with a bent elbow, away from the singularities of the arm, which it starts in.
TARGET_POSE = {
    "shoulder_pan_joint": 0.3,
    "shoulder_lift_joint": -1.2,
    "elbow_joint": 1.4,
    "wrist_1_joint": -1.7,
    "wrist_2_joint": -1.57,
    "wrist_3_joint": 0.0,
}


class ArmCheck:
    def __init__(self, timeout, use_sim_time):
        self.timeout = timeout
        self.node = rclpy.create_node("ur5e_ros2_check", parameter_overrides=[Parameter("use_sim_time", value=use_sim_time)])
        self.joints = {}
        self.description = ""
        self.node.create_subscription(JointState, "/joint_states", lambda message: self.joints.update(zip(message.name, message.position)), 10)
        self.node.create_subscription(String, "/robot_description", lambda message: setattr(self, "description", message.data), QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.servo_status = None
        self.node.create_subscription(ServoStatus, "/servo_server/status", lambda message: setattr(self, "servo_status", message.code), 10)
        self.twist_publisher = self.node.create_publisher(TwistStamped, "/servo_server/delta_twist_cmds", 10)
        self.transforms = Buffer()
        self.listener = TransformListener(self.transforms, self.node)
        self.list_client = self.node.create_client(ListControllers, "/controller_manager/list_controllers")
        self.switch_client = self.node.create_client(SwitchController, "/controller_manager/switch_controller")
        self.scene_client = self.node.create_client(ApplyPlanningScene, "/apply_planning_scene")
        self.move_client = ActionClient(self.node, MoveGroup, "/move_group")

    def spin(self, seconds, action=None):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if action is not None:
                action()
            rclpy.spin_once(self.node, timeout_sec=0.02)

    def wait(self, condition, period=0.0):
        end = time.monotonic() + self.timeout
        while time.monotonic() < end:
            if condition():
                return True
            self.spin(max(period, 0.02))
        return False

    def call(self, future, seconds=30.0):
        rclpy.spin_until_future_complete(self.node, future, timeout_sec=seconds)
        return future.result()

    def controllers(self):
        response = self.call(self.list_client.call_async(ListControllers.Request()))
        return {controller.name: controller.state for controller in response.controller} if response else {}

    def tool_position(self):
        try:
            translation = self.transforms.lookup_transform("base_link", "tool0", rclpy.time.Time()).transform.translation
        except TransformException:
            return None
        return (translation.x, translation.y, translation.z)

    def send_twist(self):
        twist = TwistStamped()
        twist.header.stamp = self.node.get_clock().now().to_msg()
        twist.header.frame_id = "base_link"
        twist.twist.linear.z = 0.05
        self.twist_publisher.publish(twist)

    def apply_obstacle(self, operation):
        # A box around the tool, which MoveIt places where the tool is when it takes the box.
        obstacle = CollisionObject(id="obstacle", operation=operation)
        obstacle.header.frame_id = "tool0"
        if operation == CollisionObject.ADD:
            obstacle.pose.orientation.w = 1.0
            obstacle.primitives = [SolidPrimitive(type=SolidPrimitive.BOX, dimensions=[0.1, 0.1, 0.1])]
            obstacle.primitive_poses = [Pose()]
            obstacle.primitive_poses[0].orientation.w = 1.0
        scene = PlanningScene(is_diff=True)
        scene.robot_state.is_diff = True
        scene.world.collision_objects = [obstacle]
        response = self.call(self.scene_client.call_async(ApplyPlanningScene.Request(scene=scene)))
        return response is not None and response.success

    def check_controllers(self):
        if not self.wait(self.list_client.service_is_ready):
            return "the controller manager did not come up within %.0f seconds" % self.timeout
        expected = {"joint_state_broadcaster": "active", "joint_trajectory_controller": "active", "forward_velocity_controller": "inactive"}
        states = {}

        def are_ready():
            states.update(self.controllers())
            return all(states.get(name) == state for name, state in expected.items())

        # Ask once per second, since every client of a service receives the answers to all of them, and a flood of answers pushes those of the spawners out of their queues.
        is_ready = self.wait(are_ready, period=1.0)
        print("Controllers: %s." % ", ".join("%s %s" % item for item in sorted(states.items())))
        return None if is_ready else "the controllers are not those of %s" % expected

    def check_topics(self):
        if not self.wait(lambda: set(TARGET_POSE) <= set(self.joints)):
            return "'/joint_states' lacks %s" % sorted(set(TARGET_POSE) - set(self.joints))
        if not self.wait(lambda: "<robot" in self.description):
            return "no robot description on '/robot_description'"
        print("'/joint_states' carries the six joints of the arm, and '/robot_description' its model.")
        return None

    def check_motion_planning(self):
        if not self.wait(self.move_client.server_is_ready):
            return "the action '/move_group' did not come up within %.0f seconds" % self.timeout
        # MoveIt Servo starts once a joint has changed after its own start, which the mock hardware, unlike a real arm, only does in a motion.
        if not self.wait(lambda: self.twist_publisher.get_subscription_count() > 0):
            return "nothing reads '/servo_server/delta_twist_cmds'"
        goal = MoveGroup.Goal()
        goal.request.group_name = "manipulator"
        goal.request.num_planning_attempts = 5
        goal.request.allowed_planning_time = 10.0
        goal.request.max_velocity_scaling_factor = 0.5
        goal.request.max_acceleration_scaling_factor = 0.5
        goal.request.goal_constraints = [Constraints(joint_constraints=[
            JointConstraint(joint_name=name, position=position, tolerance_above=0.005, tolerance_below=0.005, weight=1.0) for name, position in TARGET_POSE.items()])]
        handle = self.call(self.move_client.send_goal_async(goal))
        if handle is None or not handle.accepted:
            return "'/move_group' refused the motion"
        result = self.call(handle.get_result_async(), 60.0)
        if result is None or result.result.error_code.val != MoveItErrorCodes.SUCCESS:
            return "'/move_group' ended with the error %s" % (result.result.error_code if result else "of a timeout")
        self.spin(1.0)
        errors = {name: abs(self.joints[name] - position) for name, position in TARGET_POSE.items()}
        if max(errors.values()) > 0.02:
            return "the arm missed the planned pose by %.3f rad" % max(errors.values())
        print("MoveIt planned and executed a motion through '/move_group'.")
        return None

    def check_teleoperation(self):
        if not self.wait(lambda: self.servo_status is not None):
            return "MoveIt Servo published no status on '/servo_server/status' within %.0f seconds" % self.timeout
        if not self.wait(lambda: self.tool_position() is not None):
            return "no transform from 'base_link' to 'tool0'"

        start = self.tool_position()
        self.spin(3.0, self.send_twist)
        self.spin(1.5)
        end = self.tool_position()
        self.spin(1.5)
        rest = self.tool_position()
        moved = [after - before for before, after in zip(start, end)]
        drift = max(abs(after - before) for before, after in zip(end, rest))
        if moved[2] < 0.05 or max(abs(moved[0]), abs(moved[1])) > 0.02:
            return "a twist of 0.05 m/s along z for 3 seconds moved the tool by (%.3f, %.3f, %.3f) m" % tuple(moved)
        if drift > 0.002:
            return "the arm still moved by %.3f m after the last twist" % drift
        print("A twist on '/servo_server/delta_twist_cmds' moved the tool by %.3f m along z, and the arm stopped with it." % moved[2])
        return None

    def check_obstacle(self):
        if not self.wait(self.scene_client.service_is_ready):
            return "the service '/apply_planning_scene' did not come up within %.0f seconds" % self.timeout
        if not self.apply_obstacle(CollisionObject.ADD):
            return "MoveIt refused an obstacle on '/apply_planning_scene'"
        self.spin(2.0)
        start = self.tool_position()
        self.spin(2.0, self.send_twist)
        status = self.servo_status
        moved = max(abs(after - before) for before, after in zip(start, self.tool_position()))
        if not self.apply_obstacle(CollisionObject.REMOVE):
            return "MoveIt kept the obstacle that '/apply_planning_scene' removes"
        self.spin(2.0)
        if status != ServoStatus.HALT_FOR_COLLISION or moved > 0.002:
            return "MoveIt Servo moved the tool by %.3f m in an obstacle of the planning scene, with the status %s" % (moved, status)
        print("MoveIt Servo held the arm at an obstacle of the planning scene of MoveIt.")
        return None

    def check_controller_switch(self):
        for start, stop in (("forward_velocity_controller", "joint_trajectory_controller"), ("joint_trajectory_controller", "forward_velocity_controller")):
            request = SwitchController.Request(activate_controllers=[start], deactivate_controllers=[stop], strictness=SwitchController.Request.STRICT)
            response = self.call(self.switch_client.call_async(request))
            if response is None or not response.ok or self.controllers().get(start) != "active":
                return "the switch from '%s' to '%s' failed" % (stop, start)
            print("Switched from '%s' to '%s'." % (stop, start))
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--use-sim-time", action="store_true")
    arguments = parser.parse_args()
    rclpy.init()
    check = ArmCheck(arguments.timeout, arguments.use_sim_time)
    for step in (check.check_controllers, check.check_topics, check.check_motion_planning, check.check_teleoperation, check.check_obstacle, check.check_controller_switch):
        failure = step()
        if failure is not None:
            print("Error: The plain UR5e fails on ROS 2: " + failure + ".")
            return 1
    print("The plain UR5e runs on ROS 2 with its controllers, MoveIt, and MoveIt Servo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
