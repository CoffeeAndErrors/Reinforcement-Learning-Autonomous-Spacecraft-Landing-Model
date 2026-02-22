import sys
import os

# dynamic path setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import torch
import numpy as np
from tqdm import trange

from env.environment.lunar_lander_env import LunarLanderEnv
from agent.dqn import DQNAgent
from utils.normalize import normalize_state

MODEL_PATH = "saved_models/dqn_model.pth"
EVAL_EPISODES = 200


def evaluate():

    env = LunarLanderEnv()
    agent = DQNAgent(7, 4)

    agent.q_net.load_state_dict(torch.load(MODEL_PATH))
    agent.q_net.eval()

    success = 0
    crash = 0
    out_of_bounds = 0

    total_rewards = []
    landing_velocities = []
    fuel_remaining = []

    for _ in trange(EVAL_EPISODES):

        state, _ = env.reset()
        done = False
        episode_reward = 0

        while not done:

            norm_state = normalize_state(state)
            action = agent.act(norm_state, eps=0.0)

            state, reward, done, _, _ = env.step(action)
            episode_reward += reward

        total_rewards.append(episode_reward)

        # Evaluate terminal condition
        x, y, vx, vy, angle, ang_vel, fuel = state

        if reward > 500:
            success += 1
            landing_velocities.append(abs(vy))
            fuel_remaining.append(fuel)

        elif reward < -400:
            crash += 1
        else:
            out_of_bounds += 1

    print("\n===== EVALUATION RESULTS =====")
    print(f"Episodes: {EVAL_EPISODES}")
    print(f"Success Rate: {success / EVAL_EPISODES * 100:.2f}%")
    print(f"Crash Rate: {crash / EVAL_EPISODES * 100:.2f}%")
    print(f"Out of Bounds: {out_of_bounds / EVAL_EPISODES * 100:.2f}%")
    print(f"Average Reward: {np.mean(total_rewards):.2f}")
    print(f"Reward Std Dev: {np.std(total_rewards):.2f}")

    if success > 0:
        print(f"Average Landing Velocity: {np.mean(landing_velocities):.2f}")
        print(f"Average Fuel Remaining: {np.mean(fuel_remaining):.2f}")

if __name__ == "__main__":
    evaluate()