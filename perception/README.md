# Perception prototype

Camera pipeline for the inspection drone: frames from a ZED 2 stereo camera or a webcam are published into ROS and fed to a YOLOv7 detector, with the detections shown in RViz.

| Path | Purpose |
|---|---|
| `cv_2/scripts/image_publisher.py` | Reads the camera with OpenCV and publishes `sensor_msgs/Image` on `/webcam` at 10 Hz (cv_bridge) |
| `cv_2/scripts/image_imshow.py` | Local camera check without ROS |
| `requirements.txt` | Python dependencies of the YOLO training environment |
| [`SETUP.md`](SETUP.md) | Step-by-step setup: ROS Noetic in Docker, OpenCV, cv_bridge, YOLOv7 ROS node, ZED SDK |

```bash
roscore
rosrun cv_2 image_publisher.py
roslaunch yolov7_ros yolov7.launch   # with the weights and class file paths set in the launch file
rviz
```
