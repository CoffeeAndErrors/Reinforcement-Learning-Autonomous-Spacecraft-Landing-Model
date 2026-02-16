def compute_reward(state):
    x, y, vx, vy, angle, ang_vel, fuel = state

    if y <= 0:
        if abs(vy) < 1.0 and abs(angle) < 0.2:
            return 1000.0, True
        return -500.0, True

    reward = 0.0
    reward -= abs(x)
    reward -= 0.2 * abs(vx)
    reward -= 0.4 * abs(angle)

    if y < 3.0:
        reward -= 6.0 * abs(vy)
    else:
        reward -= 0.1 * abs(vy)

    if vy < 0:
        reward += 0.1

    return reward, False
