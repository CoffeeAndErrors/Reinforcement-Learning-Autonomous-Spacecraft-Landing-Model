"""
Visual evaluation — runs the trained DQN agent with full rendering.

Controls
--------
  Click [↺ RESET] button or press R — simulate a new landing
  ESC / close window                 — quit
"""
import sys
import os

# ── Path setup ──
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import torch
import numpy as np

from env.environment.lunar_lander_env import LunarLanderEnv
from agent.dqn import DQNAgent
from utils.normalize import normalize_state
from env.render import Renderer

MODEL_PATH = "saved_models/dqn_model.pth"


def run_visual_eval():
    env   = LunarLanderEnv()
    agent = DQNAgent(7, 4)

    if not os.path.exists(MODEL_PATH):
        print(f"ERROR: Model not found at '{MODEL_PATH}'")
        print("       Train the model first with train.py")
        return

    agent.q_net.load_state_dict(
        torch.load(MODEL_PATH, map_location=agent.device, weights_only=True)
    )
    agent.q_net.eval()
    print(f"Loaded model from {MODEL_PATH}")

    renderer = Renderer()
    print("Click [↺ RESET] or press R to simulate.   ESC to quit.\n")

    successes = 0
    crashes   = 0
    total     = 0

    while renderer.is_open:

        # ── Run one episode ──
        state, _ = env.reset()
        renderer.reset()
        done           = False
        step           = 0
        episode_reward = 0.0
        status         = None
        total         += 1
        print(f"Episode {total}", end="  ", flush=True)

        while not done and renderer.is_open:
            if renderer.pop_reset_request():
                print("↺ Reset")
                break

            norm_state = normalize_state(state)
            action     = agent.act(norm_state, eps=0.0)
            next_state, reward, done, _, _ = env.step(action)
            episode_reward += reward
            step           += 1

            if done:
                if reward > 500:
                    status = "Landed";  successes += 1
                elif reward < -400:
                    status = "Crashed"; crashes   += 1

            if not renderer.render(next_state, action=action, status=status):
                break
            state = next_state

        # ── After episode ends: freeze frame, wait for Reset ──
        if done:
            print(f"-> {(status or 'OOB'):>12}  |  Reward: {episode_reward:>8.1f}  |  Steps: {step}")
            while renderer.is_open:
                if renderer.pop_reset_request():
                    break
                if not renderer.render(state, action=0, status=status):
                    break

    # ── Summary ──
    if total:
        print(f"\n{'='*50}\n  Episodes: {total}  |  Successes: {successes}  |  Crashes: {crashes}\n{'='*50}")

    renderer.close()


if __name__ == "__main__":
    run_visual_eval()
