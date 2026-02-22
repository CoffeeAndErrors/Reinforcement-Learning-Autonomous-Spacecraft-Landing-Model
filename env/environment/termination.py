from .constants import MAX_X

def check_bounds(state):
    x, y, vx, vy, angle, ang_vel, fuel = state

    if abs(x) > MAX_X:
        return True

    return False