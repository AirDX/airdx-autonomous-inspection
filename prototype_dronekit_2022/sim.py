from turtle import pos
from dronekit import connect, VehicleMode, LocationGlobalRelative
from pymavlink import mavutil
import time
import argparse
from pid import PID

parser_description = "Control copter and send commands in GUIDED mode."
last_location_cache = None
last_attitude_cache = None

MAVLINK_GIMBAL_SYSTEM_ID = 1
MAVLINK_GIMBAL_COMPONENT_ID = 154

RIGHT = FORWARD = 0.5
LEFT = BACKWARD = -0.5
MAX_HEIGHT = 0.5
HEADING_SPEED = 30.0

def location_callback(self, attr_name, msg):
    global last_location_cache
    global pos_z
    if msg != last_location_cache:
        print(" CALLBACK ALTITUDE: ", round(msg.down, 5))
        last_location_cache = msg

def attitude_callback(self, attr_name, msg):
    global last_attitude_cache
    if msg != last_attitude_cache:
        print(" CALLBACK HEADING: ", round(msg.yaw * 180/3.1416, 5))
        last_attitude_cache = msg

def photo_callback(self, attr_name, msg): # REVIEW!!!
    print(" CALLBACK PHOTO: ", msg)

class Simulation():

    def __init__(self):
        print("INITIALIZATION PROCESS")
        self.parser = argparse.ArgumentParser(parser_description)
        self.parser.add_argument("--connect", default = "127.0.0.1:14550")
        self.args = self.parser.parse_args()
        self.baud = 921600
        

        print("CONNECTING TO VEHICLE ON: ", self.args.connect)
        self.vehicle = connect(self.args.connect, self.baud, wait_ready = True)
            
        return print("CONNECTED TO VEHICLE")

    
    def send_ned_velocity(self, velocity_x, velocity_y, velocity_z, duration):
        msg = self.vehicle.message_factory.set_position_target_local_ned_encode(
            0,       # time_boot_ms (not used)
            0, 0,    # target system, target component
            mavutil.mavlink.MAV_FRAME_LOCAL_NED, # frame
            0b0000111111000111, # type_mask (only speeds enabled)
            0, 0, 0, # x, y, z positions (not used)
            velocity_x, velocity_y, velocity_z, # x, y, z velocity in m/s
            0, 0, 0, # x, y, z acceleration (not supported yet, ignored in GCS_Mavlink)
            0, 0)    # yaw, yaw_rate (not supported yet, ignored in GCS_Mavlink) 
        
        for x in range(0, duration):
            self.vehicle.send_mavlink(msg)
            time.sleep(1)
        
        return 0
    

    def change_yaw(self, angle, direction, duration):
        rotation = 0 

        if direction == "cw": rotation = 1
        elif direction == "ccw": rotation = -1
        else: return print("DIRECTION ERROR -- cw or ccw")

        msg = self.vehicle.message_factory.command_long_encode(
            0, 0,       # target system, target component
            mavutil.mavlink.MAV_CMD_CONDITION_YAW,  # command
            0,          # confirmation
            angle,      # yaw angle in degrees
            HEADING_SPEED,      # yaw speed degrees/seconds
            rotation,   # CW = 1 / CCW = -1
            0,          # relative offset 1, absolute angle 0
            0,0,0)      # NOT USED
        
        for x in range(0, duration):
            self.vehicle.send_mavlink(msg)
            time.sleep(1)

        self.vehicle.flush()

        return print("CHANGE YAW DONE")

    
    def drone_arm_takeoff(self):

        while not self.vehicle.is_armable:
            time.sleep(0.5)
        self.vehicle.mode = VehicleMode("GUIDED")
        self.vehicle.armed = True
        while not self.vehicle.armed:
            print("WAITING FOR MOTOR ARM")
            time.sleep(1.0)
        
        print("MOTORS ARMED\nTAKEOFF")
        
        
        self.vehicle.simple_takeoff(MAX_HEIGHT)
        while True:
            if self.vehicle.location.global_relative_frame.alt >= MAX_HEIGHT* 0.95:
                break
            time.sleep(1.0)
        
        self.vehicle.add_attribute_listener("attitude", attitude_callback)
        self.vehicle.add_attribute_listener("location.local_frame", location_callback)
        self.vehicle.add_attribute_listener("gopro_set_response", photo_callback)

        return print("REACHED TARGET ALTITUDE")
    

    def trajectory(self):
        """print("SQUARE PROCESS: RIGHT")
        self.send_ned_velocity(0, RIGHT, 0, 1)
        time.sleep(5.0)"""

        print("TRAJECTORY PROCESS: TURNING ...")
        self.change_yaw(180, "ccw", 1)
        time.sleep(5.0)

        return print("END TRAJECTORY")


    def drone_land(self):
        print("LANDING PROCESS")
        self.vehicle.mode = VehicleMode("LAND")
        while True:
            if self.vehicle.location.global_relative_frame.alt <= 0.2:
                break
            time.sleep(1.0)
        return print("REACHED TARGET ALTITUDE")


    def close(self):
        self.vehicle.close()
        return print("PROCEDURE CLOSED")


    def screenshot(self):
        msg = self.vehicle.message_factory.gopro_set_request_encode(
            MAVLINK_GIMBAL_SYSTEM_ID,
            MAVLINK_GIMBAL_COMPONENT_ID,
            mavutil.mavlink.GOPRO_COMMAND_SHUTTER,
            (1, 0, 0, 0))       #MODE (0 - VIDEO / 1 - PHOTO)

        self.vehicle.send_mavlink(msg)
        self.vehicle.flush()
        return print("SCREENSHOT TAKEN")

    def main(self):
        self.drone_arm_takeoff()
        self.trajectory()
        self.screenshot()
        self.drone_land()
        self.close()
        



if __name__ == "__main__":
    sim = Simulation()
    sim.main()





