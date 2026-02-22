import gymnasium as gym
from gymnasium import spaces
import numpy as np

from .constants import *
from .states import reset_state
from .physics import apply_physics
from .rewards import compute_reward
from .termination import check_bounds

class LunarLanderEnv(gym.Env):

    def __init__(self, render_mode=None):
        super().__init__()

        self.action_space = spaces.Discrete(4)

        high = np.array([
            MAX_X, MAX_Y, MAX_V, MAX_V,
            np.pi, MAX_ANG_VEL, MAX_FUEL
        ], dtype=np.float32)

        self.observation_space = spaces.Box(-high, high, dtype=np.float32)

        self.state = None
        self.render_mode = render_mode

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.state = reset_state()
        return self.state, {}

    def step(self, action):

        self.state = apply_physics(self.state, action)

        reward, done = compute_reward(self.state)

        if check_bounds(self.state):
            done = True
            reward = -500.0

        return self.state, reward, done, False, {}

    def render(self):
        pass  # Rendering handled by teammate system