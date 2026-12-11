import numpy as np
import time

SAMPLE_TIME = 0.025

class PID():
    def __init__(self, process_variable=0.0):

        self.kp = 1.2     #its most likely to change values
        self.ki = 1
        self.kd = 0.001

        self.sample_time = SAMPLE_TIME
        self.curret_time = time.time()
        self.last_time = self.current_time
        self.delta_time = 0.0
        
        self.error = 0.0
        self.delta_error = 0.0

        self.set_point = 0.0
        self.p_term = 0.0
        self.i_term = 0.0
        self.d_term = 0.0
        self.last_error = 0.0
        self.process_variable = process_variable
        
    
    def update(self, feedback_value):
        self.error = self.set_point - feedback_value
        self.current_time = time.time()

        self.delta_time = self.current_time - self.last_time
        self.delta_error = self.error - self.last_error

        if self.delta_time >= self.sample_time:
            self.p_term = self.kp * self.error
            self.i_term += self.error * self.delta_time

            self.d_term = self.delta_error / self.delta_time

            self.last_time = self.current_time
            self.last_error = self.error

            self.process_variable = self.p_term + self.ki * self.i_term + self.kd * self.d_term

            return self.process_variable

if __name__ == "__main__":
    pid = PID()