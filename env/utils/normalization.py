import numpy as np
from env.constants import MAX_X, MAX_Y, MAX_FUEL

def normalize(state):
    x,y,vx,vy,angle,angle_velocity,fuel = state
    return np.array([
        x / MAX_X,
        y / MAX_Y,
        vx / 5.0,
        vy / 5.0,
        angle / 1.0,
        angle_velocity / 1.0,
        fuel / MAX_FUEL
    ], dtype=np.float32)

