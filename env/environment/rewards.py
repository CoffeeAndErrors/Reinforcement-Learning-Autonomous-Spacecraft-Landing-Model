import math


def _potential(y, vy, angle):
    """
    Potential-based shaping function Φ(s).

    Shaping reward F(s,s') = γΦ(s') - Φ(s) preserves optimal policy
    (Ng, Harada, Russell 1999).

    This potential encodes: "states that are low, slow, and upright
    are closer to the goal." It creates a smooth value gradient
    that Q-learning can propagate even without terminal success.
    """
    # Height potential: lower is better (y starts at 12-16)
    height_pot = -y / 16.0                          # range [-1, 0]

    # Velocity potential: slower descent is better near ground
    if y < 6.0:
        vel_pot = -abs(vy) / 8.0                    # range [-1, 0]
    else:
        vel_pot = 0.0

    # Angle potential: upright is better near ground
    if y < 6.0:
        angle_pot = -abs(angle) / math.pi           # range [-1, 0]
    else:
        angle_pot = 0.0

    return 2.0 * height_pot + 1.5 * vel_pot + 1.0 * angle_pot


def compute_reward(state):
    x, y, vx, vy, angle, ang_vel, fuel = state

    # ── Terminal rewards (graduated success basin) ──
    if y <= 0:
        # Perfect landing: very soft, upright
        if abs(vy) < 1.0 and abs(angle) < 0.2:
            return 1000.0, True

        # Good landing: reasonably soft, mostly upright
        if abs(vy) < 2.0 and abs(angle) < 0.4:
            return 750.0, True

        # Acceptable landing: survivable impact
        if abs(vy) < 3.5 and abs(angle) < 0.8:
            return 500.0, True

        # Crash
        return -500.0, True

    # ── Continuous shaping ──
    reward = 0.0

    # Position: nudge toward center
    reward -= 0.1 * abs(x)

    # Lateral velocity
    reward -= 0.02 * abs(vx)

    # Angle: encourage upright
    reward -= 0.05 * abs(angle)

    # Angular velocity: discourage spinning
    reward -= 0.02 * abs(ang_vel)

    # Near-ground velocity penalty
    if y < 3.0:
        reward -= 0.5 * abs(vy)
    else:
        reward -= 0.01 * abs(vy)

    # Descent encouragement
    if vy < 0:
        reward += 0.05

    # ── Potential-based shaping bonus ──
    # Instead of a fixed proximity bonus, we use the potential directly.
    # The potential rewards states that are: low, slow, and upright.
    # Scale is ~[-4.5, 0] → per-step delta is small (~0.1-0.5)
    # but consistently biases toward landing-ready states.
    pot = _potential(y, vy, angle)
    reward += 0.15 * pot   # scale so max shaping is ~0.7/step

    return reward, False