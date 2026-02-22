import numpy as np
import torch
import os
import sys
from collections import deque

# dynamic path setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from env.environment.lunar_lander_env import LunarLanderEnv
from agent.dqn import DQNAgent
from utils.normalize import normalize_state
from utils.reward_scaling import scale_reward
from utils.seed import set_seed, seed_env

set_seed(42)

env = LunarLanderEnv()
env = seed_env(env, 42)
agent = DQNAgent(7, 4)

episodes = 1500
eps = 1.0
eps_decay = 0.995
eps_min = 0.05
LEARN_EVERY = 4    # gradient update every N steps (speeds up wall-clock)

# ── Tracking ──
all_rewards = []
recent_outcomes = deque(maxlen=100)       # 'success', 'crash', 'oob'
recent_rewards = deque(maxlen=50)
landing_velocities = deque(maxlen=100)
fuel_remaining = deque(maxlen=100)
plateau_window = deque(maxlen=100)

# ── Per-episode metric history (saved to disk at end) ──
history_success_rate   = []
history_crash_rate     = []
history_epsilon        = []
history_avg_reward_50  = []
history_avg_land_vel   = []
history_avg_fuel       = []

# ── Best checkpoint tracking ──
best_success_rate = 0.0
best_episode = 0

print("=" * 55)
print("  DQN LUNAR LANDER — TRAINING WITH DIAGNOSTICS")
print("=" * 55)

for episode in range(episodes):

    state, _ = env.reset()
    norm_state = normalize_state(state)

    total_reward = 0
    terminal_reward = None

    for t in range(1000):

        action = agent.act(norm_state, eps)

        next_state, reward, done, _, _ = env.step(action)

        scaled_reward = scale_reward(reward)
        norm_next_state = normalize_state(next_state)

        agent.buffer.add(norm_state, action,
                         scaled_reward,
                         norm_next_state,
                         done)

        if t % LEARN_EVERY == 0:
            agent.learn()

        norm_state = norm_next_state
        total_reward += reward

        if done:
            terminal_reward = reward
            break

    # ── Classify outcome ──
    if terminal_reward is not None and terminal_reward > 500:
        recent_outcomes.append('success')
        x, y, vx, vy, angle, ang_vel, fuel = next_state
        landing_velocities.append(abs(vy))
        fuel_remaining.append(fuel)
    elif terminal_reward is not None and terminal_reward < -400:
        recent_outcomes.append('crash')
    else:
        recent_outcomes.append('oob')

    eps = max(eps_min, eps * eps_decay)

    all_rewards.append(total_reward)
    recent_rewards.append(total_reward)
    plateau_window.append(total_reward)

    # ── Compute metrics ──
    success_rate = recent_outcomes.count('success') / len(recent_outcomes) * 100
    crash_rate = recent_outcomes.count('crash') / len(recent_outcomes) * 100
    avg_reward_50 = np.mean(recent_rewards)

    avg_land_vel = np.mean(landing_velocities) if landing_velocities else 0.0
    avg_fuel = np.mean(fuel_remaining) if fuel_remaining else 0.0

    # ── Accumulate history ──
    history_success_rate.append(success_rate)
    history_crash_rate.append(crash_rate)
    history_epsilon.append(eps)
    history_avg_reward_50.append(avg_reward_50)
    history_avg_land_vel.append(avg_land_vel)
    history_avg_fuel.append(avg_fuel)

    # ── Best model checkpoint ──
    if episode >= 100 and success_rate > best_success_rate:
        best_success_rate = success_rate
        best_episode = episode
        os.makedirs("saved_models", exist_ok=True)
        torch.save(agent.q_net.state_dict(), "saved_models/dqn_best.pth")
        print(f"  ★ New best model saved! Success: {success_rate:.0f}% at episode {episode}")

    # ── Plateau detection ──
    plateau_warning = ""
    if len(plateau_window) == 100:
        first_half = np.mean(list(plateau_window)[:50])
        second_half = np.mean(list(plateau_window)[50:])
        if abs(second_half - first_half) < 5:
            plateau_warning = "  ⚠ WARNING: Learning Plateau Detected"

    # ── Print every 20 episodes (compact), detailed every 100 ──
    if episode % 100 == 0 or episode == episodes - 1:
        print(f"\n{'=' * 55}")
        print(f"  Episode {episode}")
        print(f"  Avg Reward (50):        {avg_reward_50:.1f}")
        print(f"  Success Rate (100):     {success_rate:.0f}%")
        print(f"  Crash Rate (100):       {crash_rate:.0f}%")
        print(f"  Avg Landing Velocity:   {avg_land_vel:.2f}")
        print(f"  Avg Fuel Remaining:     {avg_fuel:.1f}")
        print(f"  Epsilon:                {eps:.4f}")
        print(f"  Buffer Size:            {len(agent.buffer)}")
        if plateau_warning:
            print(plateau_warning)
        print(f"{'=' * 55}")
    elif episode % 20 == 0:
        print(f"Episode {episode:>5} | Reward: {total_reward:>8.1f} | "
              f"Avg50: {avg_reward_50:>7.1f} | "
              f"Success: {success_rate:>4.0f}%")

# ── Save final model (use best checkpoint) ──
os.makedirs("saved_models", exist_ok=True)
import shutil
best_path = "saved_models/dqn_best.pth"
final_path = "saved_models/dqn_model.pth"
if os.path.exists(best_path):
    shutil.copy2(best_path, final_path)
    print(f"\n  ★ Final model = best checkpoint (episode {best_episode}, {best_success_rate:.0f}% success)")
else:
    torch.save(agent.q_net.state_dict(), final_path)
    print("\n  Final model = last episode weights (no best checkpoint found)")

# ── Final summary ──
final_success = recent_outcomes.count('success') / len(recent_outcomes) * 100
print("\n" + "=" * 55)
print("  TRAINING COMPLETE — FINAL SUMMARY")
print("=" * 55)
print(f"  Total Episodes:         {episodes}")
print(f"  Final Success Rate:     {final_success:.1f}%")
print(f"  Final Avg Reward:       {np.mean(all_rewards):.2f}")
print(f"  Final Reward Std Dev:   {np.std(all_rewards):.2f}")
print(f"  Last 50 Avg Reward:     {np.mean(list(recent_rewards)):.2f}")
if landing_velocities:
    print(f"  Avg Landing Velocity:   {np.mean(landing_velocities):.2f}")
    print(f"  Avg Fuel Remaining:     {np.mean(fuel_remaining):.1f}")
print(f"  Best Success Rate:      {best_success_rate:.1f}% (episode {best_episode})")
print(f"  Best model saved to:    saved_models/dqn_best.pth")
print("=" * 55)

# ── Save training metrics to disk ──
os.makedirs("saved_models", exist_ok=True)
metrics_path = "saved_models/training_metrics.npz"
np.savez(
    metrics_path,
    all_rewards       = np.array(all_rewards),
    success_rate      = np.array(history_success_rate),
    crash_rate        = np.array(history_crash_rate),
    epsilon           = np.array(history_epsilon),
    avg_reward_50     = np.array(history_avg_reward_50),
    avg_land_vel      = np.array(history_avg_land_vel),
    avg_fuel          = np.array(history_avg_fuel),
    best_episode      = np.array([best_episode]),
    best_success_rate = np.array([best_success_rate]),
)
print(f"\n  ✓ Training metrics saved → {metrics_path}")
print("    Run plot_metrics.py to visualise all training curves.")
print("=" * 55)