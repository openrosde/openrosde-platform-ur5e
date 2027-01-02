#!/usr/bin/env python3

"""Check the plain UR5e in Gazebo, as 'ci/check-gazebo.bash' starts it, with no network.

It checks, with a timeout:
- that the controller manager of Gazebo runs 'joint_state_controller' and 'eff_joint_traj_controller', and holds 'joint_group_eff_controller' stopped, which the image must provide with their plugins,
- that it switches from the trajectory controller to 'joint_group_eff_controller' and back, as a teleop in another mode would, so that only the simulated arm is touched,
- that '/joint_states' carries the six joints of the arm,
- that MoveIt Servo runs and reads '/servo_server/delta_twist_cmds',
- that it moves the arm on a twist, and commands nothing more once the twists end, as in the default mode of the real arm,
- and that it stops following the twists at an obstacle that MoveIt takes on '/apply_planning_scene', also when MoveIt Servo starts after the obstacle.

Usage: check-gazebo.py [--timeout <seconds>]
"""

import argparse
import subprocess
import sys
import time

import rospy
import tf2_ros
from controller_manager_msgs.srv import ListControllers, SwitchController, SwitchControllerRequest
from geometry_msgs.msg import Pose, TwistStamped
from moveit_msgs.msg import CollisionObject, PlanningScene
from moveit_msgs.srv import ApplyPlanningScene
from sensor_msgs.msg import JointState
from shape_msgs.msg import SolidPrimitive
from std_msgs.msg import Float64, Int8
from std_srvs.srv import Empty
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

ARM_JOINTS = {"shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint", "wrist_1_joint", "wrist_2_joint", "wrist_3_joint"}

# A bent pose, since MoveIt Servo holds the arm near a singularity, such as the straight pose that Gazebo starts with.
BENT_POSE = {"shoulder_pan_joint": 0.0, "shoulder_lift_joint": -1.57, "elbow_joint": 1.57, "wrist_1_joint": -1.57, "wrist_2_joint": -1.57, "wrist_3_joint": 0.0}
# The longest time in seconds that a command of MoveIt Servo may follow the last twist.
MAXIMUM_COMMAND_DELAY = 0.3
# The status with which MoveIt Servo reports that it holds the arm for a collision.
HALT_FOR_COLLISION = 4
# The longest way in meters that the tool may go along the twist in an obstacle.
# It may sink, since MoveIt Servo holds the arm by commanding its measured pose again and again, and the simulated arm sags a little under its weight each time.
MAXIMUM_OBSTACLE_MOTION = 0.002


def controller_states(list_controllers):
    return {controller.name: controller.state for controller in list_controllers().controller}


def bend_arm(trajectory_publisher):
    """Move the arm to the bent pose."""
    trajectory = JointTrajectory(joint_names=list(BENT_POSE), points=[JointTrajectoryPoint(positions=list(BENT_POSE.values()), time_from_start=rospy.Duration(3.0))])
    trajectory_publisher.publish(trajectory)
    rospy.sleep(5.0)


def check_teleoperation():
    """Return what is wrong with the commands of MoveIt Servo during and after a twist, or 'None'."""
    command_topic = rospy.get_param("/servo_server/command_out_topic")
    trajectory_publisher = rospy.Publisher(command_topic, JointTrajectory, queue_size=1)
    twist_publisher = rospy.Publisher("/servo_server/delta_twist_cmds", TwistStamped, queue_size=1)
    time.sleep(1.0)
    bend_arm(trajectory_publisher)

    command_times = []
    subscriber = rospy.Subscriber(command_topic, JointTrajectory, lambda _: command_times.append(rospy.Time.now()))
    end = rospy.Time.now() + rospy.Duration(2.0)
    while rospy.Time.now() < end:
        twist = TwistStamped()
        twist.header.stamp = rospy.Time.now()
        twist.header.frame_id = "base_link"
        twist.twist.linear.z = -0.1
        twist_publisher.publish(twist)
        last_twist_time = twist.header.stamp
        rospy.sleep(0.02)
    rospy.sleep(3.0)
    subscriber.unregister()
    if len(command_times) < 20:
        return "MoveIt Servo sent %d commands on '%s' during 2 seconds of twists" % (len(command_times), command_topic)
    delay = (command_times[-1] - last_twist_time).to_sec()
    if delay > MAXIMUM_COMMAND_DELAY:
        return "MoveIt Servo still commanded the arm %.2f seconds after the last twist" % delay
    print("MoveIt Servo sent %d commands during 2 seconds of twists, the last one %.2f seconds after the last twist." % (len(command_times), delay))
    return None


def apply_obstacle(operation):
    """Add a box around the tool to the planning scene of MoveIt, or remove it, and tell whether MoveIt did.

    The box is large enough that the arm stays in it while it sags.
    """
    obstacle = CollisionObject(id="obstacle", operation=operation)
    obstacle.header.frame_id = "tool0"
    if operation == CollisionObject.ADD:
        obstacle.pose.orientation.w = 1.0
        obstacle.primitives = [SolidPrimitive(type=SolidPrimitive.BOX, dimensions=[0.5, 0.5, 0.5])]
        obstacle.primitive_poses = [Pose()]
        obstacle.primitive_poses[0].orientation.w = 1.0
    scene = PlanningScene(is_diff=True)
    scene.robot_state.is_diff = True
    scene.world.collision_objects = [obstacle]
    return rospy.ServiceProxy("/apply_planning_scene", ApplyPlanningScene)(scene).success


def servo_address():
    """Return the address of the node of MoveIt Servo, which changes when it starts again, or 'None'."""
    try:
        return rospy.get_master().lookupNode("/servo_server")[2] or None
    except rospy.MasterException:
        return None


def servo_listens():
    """Tell whether MoveIt Servo reads the shared command topic, which it does once its parameters and its robot model are loaded."""
    _, _, (_, subscribers, _) = rospy.get_master().getSystemState()
    return "/servo_server" in dict((topic, nodes) for topic, nodes in subscribers).get("/servo_server/delta_twist_cmds", [])


def push_tool(transforms, twist_publisher, status):
    """Send upward twists for 2 seconds, and return how far up the tool went, the last status of MoveIt Servo, and the part of the speed that it allows near an obstacle."""
    def tool_height():
        return transforms.lookup_transform("base_link", "tool0", rospy.Time(0), rospy.Duration(5.0)).transform.translation.z

    start = tool_height()
    end = rospy.Time.now() + rospy.Duration(2.0)
    while rospy.Time.now() < end:
        twist = TwistStamped()
        twist.header.stamp = rospy.Time.now()
        twist.header.frame_id = "base_link"
        twist.twist.linear.z = 0.05
        twist_publisher.publish(twist)
        rospy.sleep(0.02)
    last_status, last_scale = status.get("code"), status.get("scale")
    rospy.sleep(1.0)
    return tool_height() - start, last_status, last_scale


def check_obstacle(timeout):
    """Return what is wrong with MoveIt Servo at an obstacle of the planning scene of MoveIt, or 'None'."""
    try:
        rospy.wait_for_service("/apply_planning_scene", timeout=timeout)
    except rospy.ROSException:
        return "the service '/apply_planning_scene' did not come up within %.0f seconds" % timeout
    transforms = tf2_ros.Buffer()
    listener = tf2_ros.TransformListener(transforms)
    status = {}
    subscribers = [
        rospy.Subscriber("/servo_server/status", Int8, lambda message: status.update(code=message.data)),
        rospy.Subscriber("/servo_server/internal/collision_velocity_scale", Float64, lambda message: status.update(scale=message.data)),
    ]
    twist_publisher = rospy.Publisher("/servo_server/delta_twist_cmds", TwistStamped, queue_size=1)
    trajectory_publisher = rospy.Publisher(rospy.get_param("/servo_server/command_out_topic"), JointTrajectory, queue_size=1)
    rospy.sleep(2.0)
    bend_arm(trajectory_publisher)

    failure = None
    if not apply_obstacle(CollisionObject.ADD):
        return "MoveIt refused an obstacle on '/apply_planning_scene'"
    rospy.sleep(2.0)
    moved, code, _ = push_tool(transforms, twist_publisher, status)
    if code != HALT_FOR_COLLISION or moved > MAXIMUM_OBSTACLE_MOTION:
        failure = "MoveIt Servo moved the tool up by %.3f m in an obstacle of the planning scene, with the status %s" % (moved, code)
    else:
        print("MoveIt Servo stopped following the twists at an obstacle of the planning scene of MoveIt, and the tool sank by %.3f m." % max(0.0, -moved))

    # Start the teleop again, whose nodes take the place of those of the same name, so that MoveIt Servo is younger than the obstacle.
    teleop = None
    if failure is None:
        old_servo = servo_address()
        teleop = subprocess.Popen(["roslaunch", "openrosde_ur5e_launch", "ur5e_teleop_default_gazebo.launch"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        deadline = time.time() + timeout
        # Wait for the new node to listen, since it publishes no status before the first twist.
        while (servo_address() in (None, old_servo) or not servo_listens()) and time.time() < deadline:
            time.sleep(0.5)
        status.clear()
        if servo_address() in (None, old_servo) or not servo_listens():
            failure = "MoveIt Servo did not start again within %.0f seconds" % timeout
        else:
            rospy.sleep(3.0)
            bend_arm(trajectory_publisher)
            moved, code, _ = push_tool(transforms, twist_publisher, status)
            if code != HALT_FOR_COLLISION or moved > MAXIMUM_OBSTACLE_MOTION:
                failure = "MoveIt Servo moved the tool up by %.3f m in an obstacle that is older than itself, with the status %s" % (moved, code)
            else:
                print("MoveIt Servo stopped following the twists at an obstacle that is older than itself.")

    if not apply_obstacle(CollisionObject.REMOVE) and failure is None:
        failure = "MoveIt kept the obstacle that '/apply_planning_scene' removes"
    rospy.sleep(2.0)
    if failure is None:
        # MoveIt Servo stays stopped after a collision until this service resets it.
        rospy.ServiceProxy("/servo_server/reset_servo_status", Empty)()
        # The motion itself tells nothing here, since the simulated arm sags more than it follows a slow twist.
        _, code, scale = push_tool(transforms, twist_publisher, status)
        if code == HALT_FOR_COLLISION or scale != 1.0:
            failure = "MoveIt Servo still held the arm back once the obstacle was gone, with the status %s and the part %s of its speed" % (code, scale)
        else:
            print("MoveIt Servo followed the twists at their full speed once the obstacle was gone.")
    for subscriber in subscribers:
        subscriber.unregister()
    listener.unregister()
    if teleop is not None:
        teleop.terminate()
        teleop.wait()
    return failure


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=240.0)
    arguments = parser.parse_args()
    rospy.init_node("ur5e_gazebo_check", anonymous=True, disable_signals=True)
    failures = []

    # Wait for the controller manager, then for the controllers that the bringup spawns.
    try:
        rospy.wait_for_service("/controller_manager/list_controllers", timeout=arguments.timeout)
        rospy.wait_for_service("/controller_manager/switch_controller", timeout=arguments.timeout)
    except rospy.ROSException:
        print("The controller manager of Gazebo did not come up within %.0f seconds." % arguments.timeout)
        return 1
    list_controllers = rospy.ServiceProxy("/controller_manager/list_controllers", ListControllers)
    switch_controller = rospy.ServiceProxy("/controller_manager/switch_controller", SwitchController)
    expected = {"joint_state_controller": "running", "eff_joint_traj_controller": "running", "joint_group_eff_controller": "initialized"}
    deadline = time.time() + arguments.timeout
    states = {}
    while time.time() < deadline:
        states = controller_states(list_controllers)
        if all(states.get(name) == state for name, state in expected.items()):
            break
        time.sleep(1.0)
    for name, state in expected.items():
        if states.get(name) != state:
            failures.append("controller '%s' is '%s' rather than '%s'" % (name, states.get(name), state))
    print("Controllers: %s." % ", ".join("%s %s" % item for item in sorted(states.items())))

    # Switch to the group effort controller and back, which moves nothing but the simulated arm.
    if not failures:
        for start, stop in (("joint_group_eff_controller", "eff_joint_traj_controller"), ("eff_joint_traj_controller", "joint_group_eff_controller")):
            response = switch_controller(start_controllers=[start], stop_controllers=[stop], strictness=SwitchControllerRequest.STRICT, start_asap=False, timeout=5.0)
            if not response.ok or controller_states(list_controllers).get(start) != "running":
                failures.append("the switch from '%s' to '%s' failed" % (stop, start))
            else:
                print("Switched from '%s' to '%s'." % (stop, start))

    # Check the joint states of the arm.
    try:
        joint_state = rospy.wait_for_message("/joint_states", JointState, timeout=arguments.timeout)
        missing = sorted(ARM_JOINTS - set(joint_state.name))
        if missing:
            failures.append("'/joint_states' lacks %s" % missing)
        else:
            print("'/joint_states' carries the six joints of the arm.")
    except rospy.ROSException:
        failures.append("no message on '/joint_states'")

    # Check that MoveIt Servo runs and reads the shared command topic, which it subscribes to once its parameters and its robot model are loaded.
    deadline = time.time() + arguments.timeout
    while not servo_listens() and time.time() < deadline:
        time.sleep(1.0)
    if not servo_listens():
        failures.append("'/servo_server' does not read '/servo_server/delta_twist_cmds'")
    else:
        print("'/servo_server' reads '/servo_server/delta_twist_cmds'.")
        failure = check_teleoperation() or check_obstacle(arguments.timeout)
        if failure:
            failures.append(failure)

    if failures:
        print("The plain UR5e fails in Gazebo:")
        for failure in failures:
            print("  - " + failure)
        return 1
    print("The plain UR5e runs in Gazebo with its controllers, MoveIt, and MoveIt Servo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
