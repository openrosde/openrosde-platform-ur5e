# General guidelines and recommendations for writing 'Dockerfile':
# https://docs.docker.com/engine/userguide/eng-image/dockerfile_best-practices/

################################################################################

# Inherit from the OpenRoSDE base image of ROS 2 which provides all common tools.
ARG OPENROSDE_BASE_IMAGE=ghcr.io/openrosde/openrosde-base-ros2:main
FROM ${OPENROSDE_BASE_IMAGE}

################################################################################

# Install the UR5e robot ROS 2 dependencies, which the ROS 2 repositories release for Lyrical, so the platform builds no source of the driver.
# https://docs.universal-robots.com/Universal_Robots_ROS_Documentation/

# Gather the packages of Universal Robots: the driver with its controllers, the extraction of the calibration, the description, and the simulation in Gazebo.
RUN apt-get update && apt-get install -y --no-install-recommends \
  ros-lyrical-ur-calibration \
  ros-lyrical-ur-client-library \
  ros-lyrical-ur-controllers \
  ros-lyrical-ur-description \
  ros-lyrical-ur-robot-driver \
  ros-lyrical-ur-simulation-gz \
  && apt-get clean && rm -rf /var/lib/apt/lists/*

# Gather the motion planning and the teleoperation of the arm: MoveIt with its Servo node, and the controllers that both command.
RUN apt-get update && apt-get install -y --no-install-recommends \
  ros-lyrical-gz-ros2-control \
  ros-lyrical-moveit \
  ros-lyrical-moveit-configs-utils \
  ros-lyrical-moveit-servo \
  ros-lyrical-ros2-control \
  ros-lyrical-ros2-controllers \
  && apt-get clean && rm -rf /var/lib/apt/lists/*

################################################################################

# Set the platform identifier as an environment variable.
ARG OPENROSDE_ROBOT_PLATFORM=ur5e-ros2
ENV OPENROSDE_ROBOT_PLATFORM=${OPENROSDE_ROBOT_PLATFORM}

# Pass variables for version traceability.
ARG OPENROSDE_DOCKERFILE_COMMIT_SHORT_SHA
ENV OPENROSDE_DOCKER_IMAGE_VERSION=${OPENROSDE_DOCKERFILE_COMMIT_SHORT_SHA}
