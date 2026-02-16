import random

def reset():
    """ Environment State Initialization """
    
    x = random.uniform(-2.0,2.0)
    y = random.uniform(10.0,14.0)

    vx = random.uniform(-0.5,0.5)
    vy = random.uniform(-1.0,-0.5)

    angle = random.uniform(-0.2,0.2)
    angular_velocity = random.uniform(-0.1,0.1)

    fuel = 100.0

    return (x,y,vx,vy,angle,angular_velocity,fuel)