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
- **Inspection photos and client data.**

## Team

| | Role |
|---|---|
| **Mario J. Cervantes** | Founder and CEO of AIRDX. Conceived the product, funded it, hired and led the team, set the requirements, and worked on the code with the developers. Wrote the perception setup notes. |
| **Noé S. Sánchez** | ROS and Gazebo simulation: guidance and offboard nodes, worlds, drone models, dashboard |
| **Jorge Askur** | Inspection dashboard |
| **Farid Roldán** | ROS inspection stack |
| **Luis Caramos** | CAD model of the DX1-mini |

This is a cleaned public copy. The full commit history, which credits each developer for the parts they integrated, stays in AIRDX's private repositories.

## Rights

© AIRDX Technologies. All rights reserved. The source is shared so others can read and learn from it; please ask before reusing it in a product. Third-party components (PX4, MAVROS, Gazebo, YOLOv7, OctoMap, three.js) keep their own licenses.
