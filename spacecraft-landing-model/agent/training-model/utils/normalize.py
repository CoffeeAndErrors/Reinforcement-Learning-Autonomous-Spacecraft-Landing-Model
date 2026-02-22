import numpy as np
from env.environment.constants import MAX_X, MAX_Y, MAX_V, MAX_FUEL

def normalize_state(state):
    x, y, vx, vy, angle, ang_vel, fuel = state

    return np.array([
        x / MAX_X,
        y / MAX_Y,
        vx / MAX_V,
        vy / MAX_V,
        angle / 3.14159,
        ang_vel / 5.0,
        fuel / MAX_FUEL
    ], dtype=np.float32)