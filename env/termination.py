from env.constants import MAX_X

def check_termination(state):
    x,y,vx,vy,angle,angular_velocity,fuel = state

    if abs(x) > MAX_X:
        return "OutOfBounds"
    if y <= 0:
        if abs(vy) < 1.00 and abs(angle) < 0.2:
            return "Landed"
        else:
            return "Crashed"
            
    return None     
