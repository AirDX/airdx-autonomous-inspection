# AIRDX autonomous aircraft inspection

Software for a drone that inspects a commercial aircraft on its own: it flies a planned route around the fuselage and wings, streams camera and LiDAR data into ROS, and hands the photos to a 3D dashboard where an inspector reviews them on a model of the aircraft.

Built at **AIRDX Technologies**, a company I founded, funded and led. I hired a small team of engineers to build it with me; their names and roles are under [Team](#team).

![Software architecture](docs/architecture.svg)

## What's in this repository

| Folder | What it does | Stack |
|---|---|---|
| [`ros/inspection_master`](ros/inspection_master) | Waypoint guidance and offboard control for the inspection flight, Gazebo worlds and launch files | ROS Noetic, C++, Python, MAVROS, PX4 / ArduPilot SITL, Gazebo 11 |
| [`perception`](perception) | Camera capture into ROS for a YOLOv7 detector, ZED 2 stereo camera setup notes | OpenCV, cv_bridge, YOLOv7, ZED SDK, Docker |
| [`dashboard`](dashboard) | Post-flight 3D review: loads the aircraft model, marks where each photo was taken, steps through the photos | three.js, Node.js / Express |
| [`prototype_dronekit_2022`](prototype_dronekit_2022) | The first version (2022): DroneKit/MAVLink guided-mode control with a PID loop | Python, DroneKit, pymavlink |
| [`tools`](tools) | Reproduces the route figure below from the waypoints in the ROS node | Python, Matplotlib |

## How the inspection flight works

1. `path_ref.py` holds the inspection route as 14 waypoints around the aircraft. It publishes the active waypoint on `/uav/ref` and listens to the vehicle's position on `/mavros/local_position/pose`. When the drone is within **1 m** of the waypoint for **1 s**, it moves on to the next one. At the end, it loops.
2. `ref_offboard_control` (C++) streams that reference to the autopilot at **20 Hz** through MAVROS, puts the vehicle in OFFBOARD mode and arms it. It follows the PX4 offboard-control pattern, which needs a steady setpoint stream before the mode switch.
3. The autopilot runs in software-in-the-loop with Gazebo 11. The launch files use **PX4 SITL**; the `Dockerfile` builds an **ArduPilot SITL** + ROS Noetic + MAVROS + Gazebo environment, so the stack was tried on both autopilots.
4. A simulated 2D LiDAR is converted to a point cloud (`laserscan_pointcloud.py`) for 3D occupancy mapping with OctoMap. The camera feeds a YOLOv7 node for detection.
5. After the flight, the dashboard places the photos on the aircraft model so damage can be reviewed by location.

![Inspection route](docs/inspection_route.png)

The figure is a kinematic replay of the waypoint-switching logic with assumed vehicle limits. It shows the shape of the route, not flight data. Regenerate it with `python3 tools/plot_route.py`.

## Gallery

Screenshots from the team's development runs. The first four come from the ROS Noetic and Gazebo 11 stack in this repository. The last two come from the later ROS 2 / Gazebo Sim work on LiDAR–inertial odometry (LIO), which uses the open-source FAST-LIO and Point-LIO algorithms from the HKU MARS Lab with AIRDX's Unitree L1 LiDAR on the DX1-mini. That integration is not in this repository yet; the upstream code AIRDX builds on is kept as forks: [AirDX/point_lio_ros2](https://github.com/AirDX/point_lio_ros2) (Daniel Florea's ROS 2 port of Point-LIO) and [AirDX/unilidar_sdk](https://github.com/AirDX/unilidar_sdk) (Unitree's L1 driver).

<table>
<tr>
<td width="50%"><img src="docs/gallery/gazebo_md80_drone_lidar.jpg" alt="Gazebo 11: hexacopter with a 2D LiDAR beside an MD-80 class aircraft"><br><sub><b>Gazebo 11:</b> inspection drone with a 2D LiDAR (blue fan) beside an MD-80 class aircraft.</sub></td>
<td width="50%"><img src="docs/gallery/rviz_inspection_pointcloud.jpg" alt="RViz: LiDAR point cloud of the aircraft with inspection.rviz"><br><sub><b>RViz, May 2023:</b> the aircraft rebuilt from <code>/lidar/pointcloud</code> with this repo's <code>inspection.rviz</code>, OctoMap cells on <code>/occupied_cells_vis_array</code>.</sub></td>
</tr>
<tr>
<td><img src="docs/gallery/gazebo_a320_world.jpg" alt="Gazebo 11: A320 inspection world"><br><sub><b>Gazebo 11, 2023:</b> the A320 inspection world.</sub></td>
<td><img src="docs/gallery/dashboard_a320_frames.jpg" alt="Inspection dashboard showing an A320 with fuselage frame stations"><br><sub><b>Inspection dashboard:</b> A320 model loaded in the browser, with fuselage frame stations drawn on the surface.</sub></td>
</tr>
<tr>
<td><img src="docs/gallery/fastlio_mapping_a320.jpg" alt="Gazebo Sim and RViz2: FAST-LIO map of an A320 with the drone trajectory"><br><sub><b>Gazebo Sim + RViz2, Jul 2024:</b> LiDAR–inertial odometry (FAST-LIO) maps the aircraft while the drone flies; the blue tube is its estimated trajectory.</sub></td>
<td><img src="docs/gallery/gazebo_sim_wing_scan.jpg" alt="Gazebo Sim and Foxglove: live LiDAR scan under the wing"><br><sub><b>Gazebo Sim + Foxglove, Jun 2024:</b> live 3D LiDAR scan as the drone passes under the wing and engine (photo of the screen).</sub></td>
</tr>
</table>

## Run it

**Simulation** (Ubuntu 20.04, ROS Noetic, PX4 or ArduPilot SITL, Gazebo 11)
```bash
# build the environment (ArduPilot SITL + ROS Noetic + MAVROS + Gazebo 11)
docker build -t airdx-sim ros/

# in a catkin workspace containing ros/inspection_master
catkin build inspection_master && source devel/setup.bash
roslaunch inspection_master inspection_iris.launch   # PX4 SITL + RViz + offboard handler
roslaunch inspection_master trajectory1.launch       # waypoint publisher + offboard control
```

**Dashboard**
```bash
cd dashboard && npm install && npm run dev   # http://localhost:3000
```
Then load an aircraft `.obj`, the camera poses `.json` and the photos with the file picker.

## Not included, on purpose

- **Aircraft 3D models** (A320, A321, MD-80). The worlds expect them under `models/` (for example `model://A320/A320.stl`). They are kept out until their licenses are confirmed.
- **DX1 drone CAD and the Vulcan G401 meshes.** These are AIRDX hardware designs. The SDF files are included; the meshes are not.
- **Inspection photos and client data.** The gallery shows simulation screenshots only.

## Team

| | Role |
|---|---|
| **Mario J. Cervantes** | Founder and CEO of AIRDX. Conceived the product, funded it, hired and led the team, set the requirements, and worked on the code with the developers. Wrote the perception setup notes. |
| **Noé S. Sánchez / Mario J. Cervantes** | ROS and Gazebo simulation: guidance and offboard nodes, worlds, drone models, dashboard |
| **Jorge Askur / Mario J. Cervantes** | Inspection dashboard; first LiDAR–inertial odometry (FAST-LIO) runs in Gazebo Sim |
| **Jorge López / Mario J. Cervantes** | Point-LIO with the Unitree L1 LiDAR on the DX1-mini |
| **Farid Roldán** | ROS inspection stack, in the early stage when the company was called DAEREO |
| **Luis Ramos** | CAD model of the DX1-mini |

This is a cleaned public copy. The full commit history, which credits each developer for the parts they integrated, stays in AIRDX's private repositories.

## Rights

© AIRDX Technologies. All rights reserved. The source is shared so others can read and learn from it; please ask before reusing it in a product. Third-party components (PX4, MAVROS, Gazebo, YOLOv7, OctoMap, three.js) keep their own licenses.
