# First prototype (2022)

The first version of the AIRDX inspection software, before the ROS stack: Python scripts that drive an ArduPilot copter in GUIDED mode over MAVLink, on a Raspberry Pi companion computer.

| File | Purpose |
|---|---|
| `sim.py` | Connects with DroneKit, switches to GUIDED, takes off, flies a scripted pattern with MAVLink NED velocity and yaw commands, triggers the camera, and lands; altitude and heading callbacks |
| `pid.py` | PID controller class |
| `test.py` | Arm-and-takeoff test against SITL (`--connect 127.0.0.1:14550`) |
| `camera.py` | Raspberry Pi camera preview and capture (picamera2 + Qt) |
| `MD80.world` | Gazebo world with an MD-80 class aircraft placeholder |

```bash
pip install dronekit pymavlink
python3 test.py --connect 127.0.0.1:14550
```
