# Perception setup notes

How the perception environment was built: ROS Noetic in Docker, OpenCV, the YOLOv7 ROS node and the ZED 2 SDK. Condensed from Mario Cervantes's original setup slides.

## 1. ROS Noetic container
```bash
docker pull osrf/ros:noetic-desktop-full
docker run -it --name cv_hexa osrf/ros:noetic-desktop-full
source /opt/ros/noetic/setup.bash
```

## 2. Python and OpenCV
```bash
sudo apt update && sudo apt upgrade
sudo apt install python3-pip python3-rospkg
sudo pip3 install --upgrade pip
pip3 install opencv-python opencv-contrib-python numpy scipy
sudo apt install ros-noetic-cv-bridge ros-noetic-rviz
```

## 3. Workspace and camera package
```bash
mkdir -p ~/ws/src && cd ~/ws/src
catkin_create_pkg cv_2 rospy cv_bridge sensor_msgs
# add scripts/image_publisher.py and scripts/image_imshow.py
cd ~/ws && catkin_make && source devel/setup.bash
```

## 4. YOLOv7 ROS node
```bash
sudo apt install python3-catkin-tools ros-noetic-vision-msgs ros-noetic-geometry-msgs python3-tk
cd ~/ws/src && git clone <yolov7-ros repository>
cd yolov7-ros && pip install -r requirements.txt
```
- Download the YOLOv7 weights (`yolov7.pt`, or YOLOv7-X) and set their path and the class file (`coco.txt`) in the launch file.
- Set the input topic to the camera: `/webcam` for a webcam; the ZED publishes its own topics.
- Run `roscore`, `rosrun cv_2 image_publisher.py`, `roslaunch yolov7_ros yolov7.launch`, then add the detection image in RViz.

Training a custom model used the Ultralytics YOLOv5 repository (`pip3 install -r requirements.txt`) and YOLOv7 training.

## 5. ZED 2 SDK in the container
- Check the CUDA driver on the host first.
- Download the ZED SDK for the container's Ubuntu version (Ubuntu 20.04, CUDA 11.8, SDK 4.0.2) and copy it in:
```bash
docker cp ZED_SDK_Ubuntu20_cuda11.8_v4.0.2.zstd.run cv_hexa:/root/
sudo apt install zstd
chmod +x ZED_SDK_Ubuntu20_cuda11.8_v4.0.2.zstd.run
./ZED_SDK_Ubuntu20_cuda11.8_v4.0.2.zstd.run -- silent
```
