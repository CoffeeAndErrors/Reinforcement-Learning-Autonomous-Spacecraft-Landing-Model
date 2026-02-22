import numpy as np
from .constants import MAX_FUEL

def reset_state():
    return np.array([
        np.random.uniform(-2, 2),      # x
        np.random.uniform(12, 16),     # y
        0.0,                           # vx
        -1.0,                          # vy
        0.0,                           # angle
        0.0,                           # angular velocity
        MAX_FUEL                       # fuel
    ], dtype=np.float32)