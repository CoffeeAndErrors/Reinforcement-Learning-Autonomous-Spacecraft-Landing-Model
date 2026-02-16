import math
import numpy as np
from .constants import *

def apply_physics(state, action):
    x, y, vx, vy, angle, ang_vel, fuel = state

    # Gravity
    vy -= GRAVITY * DT

    # Main thrust
    if action == 1 and fuel > 0:
        vx += MAIN_THRUST * math.sin(angle) * DT
        vy += MAIN_THRUST * math.cos(angle) * DT
        fuel -= FUEL_COST_MAIN

    # Left
    if action == 2 and fuel > 0:
        ang_vel += SIDE_THRUST * DT
        fuel -= FUEL_COST_SIDE

    # Right
    if action == 3 and fuel > 0:
        ang_vel -= SIDE_THRUST * DT
        fuel -= FUEL_COST_SIDE

    # Update rotation
    angle += ang_vel * DT

    # Update position
    x += vx * DT
    y += vy * DT

    return np.array([x, y, vx, vy, angle, ang_vel, fuel], dtype=np.float32)




    
