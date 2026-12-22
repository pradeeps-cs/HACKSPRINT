cmake_minimum_required(VERSION 3.8)

project(lunavx_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(
  ${PROJECT_NAME}
  "msg/TerrainHazard.msg"
  "msg/RoverHealth.msg"
  "msg/ProspectingEvidence.msg"
  "msg/SafetyDecision.msg"
  "msg/MissionState.msg"
  "msg/MissionCommand.msg"
  DEPENDENCIES std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
