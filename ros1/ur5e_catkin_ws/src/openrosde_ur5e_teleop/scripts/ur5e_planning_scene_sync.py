#!/usr/bin/env python3

"""Give MoveIt Servo the obstacles that 'move_group' already knew before MoveIt Servo started.

MoveIt Servo follows the changes that 'move_group' publishes of its planning scene.
'move_group' publishes the whole scene only once, when it starts, so a later MoveIt Servo would move the arm into every obstacle that is older than itself.
This node publishes on the same topic, and sends the obstacles of 'move_group' to each node that starts to listen there, and to that node alone.
"""

import threading

import rospy
from moveit_msgs.msg import PlanningScene, PlanningSceneComponents
from moveit_msgs.srv import GetPlanningScene, GetPlanningSceneRequest


class Ur5ePlanningSceneSyncNode(rospy.SubscribeListener):
    def __init__(self):
        super(Ur5ePlanningSceneSyncNode, self).__init__()
        self.planning_scene_topic = rospy.get_param("~planning_scene_topic", "/move_group/monitored_planning_scene")
        self.planning_scene_service = rospy.get_param("~planning_scene_service", "/get_planning_scene")
        self.publisher = rospy.Publisher(self.planning_scene_topic, PlanningScene, subscriber_listener=self, queue_size=10)

    def peer_subscribe(self, topic_name, topic_publish, peer_publish):
        # Answer in a thread of its own, since this callback holds the connections of the other listeners.
        threading.Thread(target=self.send_obstacles, args=(peer_publish,), daemon=True).start()

    def send_obstacles(self, peer_publish):
        try:
            # Ask a second later, so that the new listener is connected to 'move_group' too and misses no change in between.
            rospy.rostime.wallsleep(1.0)
            rospy.wait_for_service(self.planning_scene_service)
            request = GetPlanningSceneRequest()
            request.components.components = (
                PlanningSceneComponents.WORLD_OBJECT_NAMES
                | PlanningSceneComponents.WORLD_OBJECT_GEOMETRY
                | PlanningSceneComponents.ROBOT_STATE_ATTACHED_OBJECTS
            )
            known = rospy.ServiceProxy(self.planning_scene_service, GetPlanningScene)(request).scene

            # Send the obstacles as a change, so that the listener keeps one that came in the meantime.
            scene = PlanningScene(is_diff=True)
            scene.robot_state.is_diff = True
            scene.robot_state.attached_collision_objects = known.robot_state.attached_collision_objects
            scene.world.collision_objects = known.world.collision_objects
            peer_publish(scene)
            rospy.loginfo(
                "Sent %d obstacles and %d attached objects of MoveIt to a new listener of %s",
                len(scene.world.collision_objects),
                len(scene.robot_state.attached_collision_objects),
                self.planning_scene_topic,
            )
        except (rospy.ROSException, rospy.ServiceException) as error:
            if not rospy.is_shutdown():
                rospy.logerr("A new listener of %s may miss obstacles that MoveIt knows: %s", self.planning_scene_topic, error)


if __name__ == "__main__":
    rospy.init_node("ur5e_planning_scene_sync")
    Ur5ePlanningSceneSyncNode()
    rospy.spin()
