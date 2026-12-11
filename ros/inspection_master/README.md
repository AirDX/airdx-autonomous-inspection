# inspection_master

ROS Noetic package for the AIRDX inspection flight.

| File | Purpose |
|---|---|
| `src/path_ref.py` | Publishes the active inspection waypoint on `/uav/ref`; advances when the vehicle is within 1 m for 1 s |
| `src/ref_offboard_control.cpp` | Streams `/uav/ref` to `/mavros/setpoint_position/local` at 20 Hz, switches to OFFBOARD and arms |
| `src/offb_handler.cpp` | Mode and arming handler only, for manual or keyboard flights |
| `src/laserscan_pointcloud.py` | Converts the simulated `LaserScan` into `PointCloud2` for mapping |
| `src/transforms.cpp` | Broadcasts the `map → base_link` transform |
| `launch/` | PX4 SITL + RViz (`inspection_iris`, `keyboard_iris`), MAVROS link (`mavros`), Gazebo world + drone spawn (`gazebo`), route + control (`trajectory1`) |
| `worlds/`, `models/` | Gazebo worlds for A320, A321 and MD-80 class aircraft; Vulcan G401 and Iris drone SDFs (meshes not included, see the main README) |

Typical run:
```bash
roslaunch inspection_master inspection_iris.launch
roslaunch inspection_master trajectory1.launch
```
