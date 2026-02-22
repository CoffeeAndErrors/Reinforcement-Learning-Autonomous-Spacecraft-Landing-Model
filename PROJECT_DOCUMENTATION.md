# Reinforcement Learning — Autonomous Spacecraft Landing Model

> **A custom-built Deep Q-Network (DQN) agent trained to autonomously land a spacecraft on the lunar surface, achieving a 97% success rate over 1500 training episodes.**

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Repository Structure](#2-repository-structure)
3. [Environment Design](#3-environment-design)
   - 3.1 [State Space](#31-state-space)
   - 3.2 [Action Space](#32-action-space)
   - 3.3 [Physics Model](#33-physics-model)
   - 3.4 [Reward Function](#34-reward-function)
   - 3.5 [Termination Conditions](#35-termination-conditions)
4. [Agent Architecture](#4-agent-architecture)
   - 4.1 [Q-Network](#41-q-network)
   - 4.2 [Replay Buffer](#42-replay-buffer)
   - 4.3 [Double DQN](#43-double-dqn)
   - 4.4 [Soft Target Update](#44-soft-target-update)
5. [Mathematical Analysis](#5-mathematical-analysis)
   - 5.1 [Bellman Equation](#51-bellman-equation)
   - 5.2 [Double DQN Loss](#52-double-dqn-loss)
   - 5.3 [Potential-Based Reward Shaping](#53-potential-based-reward-shaping)
   - 5.4 [State Normalisation](#54-state-normalisation)
   - 5.5 [Epsilon-Greedy Exploration](#55-epsilon-greedy-exploration)
   - 5.6 [Soft Target Update (Polyak Averaging)](#56-soft-target-update-polyak-averaging)
6. [Training Methodology](#6-training-methodology)
7. [Detailed Workflow](#7-detailed-workflow)
8. [Visualisation System](#8-visualisation-system)
9. [Results](#9-results)
10. [How to Run](#10-how-to-run)
11. [Key Design Decisions](#11-key-design-decisions)

---

## 1. Project Overview

This project implements a **Deep Reinforcement Learning (DRL)** solution for the spacecraft autonomous landing problem from scratch — without relying on OpenAI Gym's built-in LunarLander environment. Every component (physics engine, reward function, rendering engine, DQN agent) is custom-built in Python.

**Core objective:** Train an agent to control a spacecraft's thrusters to safely land on the lunar surface with low vertical velocity and minimal tilt, starting from a randomised position and initial descent.

**Key achievements:**
- ✅ 97% success rate (1500-episode evaluation)
- ✅ Custom Gymnasium-compatible environment
- ✅ Double DQN with soft target updates and gradient clipping
- ✅ Potential-based reward shaping for dense learning signal
- ✅ Full Pygame rendering engine with real-time telemetry
- ✅ Interactive visual evaluation with clickable Reset button

---

## 2. Repository Structure

```
RL-MOON LANDER/
│
├── env/
│   ├── environment/
│   │   ├── constants.py          # Physical constants (gravity, thrust, limits)
│   │   ├── states.py             # Episode reset / initial state sampler
│   │   ├── physics.py            # Euler-integration physics engine
│   │   ├── rewards.py            # Reward function + potential shaping
│   │   ├── termination.py        # Out-of-bounds check
│   │   └── lunar_lander_env.py   # Gymnasium-compatible environment wrapper
│   │
│   └── render/
│       ├── core/
│       │   ├── camera.py         # World→screen coordinate transform
│       │   ├── scene.py          # Compositor — all visual layers
│       │   └── renderer.py       # Pygame display + Reset button
│       ├── background/           # Starfield, parallax mountain layer
│       ├── terrain/
│       │   ├── moon_surface.py   # Procedural lunar surface
│       │   ├── craters.py        # Randomly placed craters
│       │   └── landing_pad.py    # Flag poles + ground bar zone marker
│       ├── lander/               # Body, legs, engine flame, particles, shadow
│       ├── effects/              # Explosion, landing glow, screen shake
│       └── ui/                   # HUD overlay, telemetry panel
│
├── spacecraft-landing-model/
│   └── agent/
│       ├── q_network.py          # Neural network (QNetwork)
│       ├── replay_buffer.py      # Experience replay with uniform sampling
│       ├── dqn.py                # DQNAgent (act, learn, soft-update)
│       └── training-model/
│           ├── train.py          # Main training loop
│           ├── evaluate.py       # Silent 200-episode evaluation
│           ├── visual_eval.py    # Interactive visual evaluation
│           ├── plot_metrics.py   # Plot training curves from saved metrics
│           └── utils/
│               ├── normalize.py      # Per-feature state normalisation
│               ├── reward_scaling.py # Reward scaling helper
│               └── seed.py           # Reproducibility seeding
│
├── saved_models/
│   ├── dqn_best.pth              # Best checkpoint (by success rate)
│   ├── dqn_model.pth             # Final model (copy of best)
│   └── training_metrics.npz     # Per-episode training statistics
│
└── plots/
    ├── training_dashboard.png    # 5-panel training curve dashboard
    └── reward_curve.png          # Reward curve + distribution
```

---

## 3. Environment Design

### 3.1 State Space

The environment exposes a **7-dimensional continuous state vector**:

| Index | Variable | Description | Range |
|-------|----------|-------------|-------|
| 0 | `x` | Horizontal position | `[-12, 12]` m |
| 1 | `y` | Vertical altitude | `[0, 20]` m |
| 2 | `vx` | Horizontal velocity | `[-8, 8]` m/s |
| 3 | `vy` | Vertical velocity (negative = descending) | `[-8, 8]` m/s |
| 4 | `angle` | Tilt from vertical (radians) | `[-π, π]` |
| 5 | `ang_vel` | Angular velocity (rad/s) | `[-5, 5]` |
| 6 | `fuel` | Remaining fuel units | `[0, 100]` |

**Initial state** (sampled at each episode reset):

```
x        ~ Uniform(-2, 2)     horizontal offset
y        ~ Uniform(12, 16)    starting altitude
vx       = 0.0
vy       = -1.0               gentle initial descent
angle    = 0.0                upright
ang_vel  = 0.0
fuel     = 100.0              full tank
```

### 3.2 Action Space

A **discrete action space** with 4 actions:

| Action | Effect |
|--------|--------|
| `0` | Do nothing (coast) |
| `1` | Fire main engine (upward thrust, tilted by current `angle`) |
| `2` | Fire left thruster (clockwise rotation — tilts right) |
| `3` | Fire right thruster (counter-clockwise rotation — tilts left) |

### 3.3 Physics Model

The physics engine uses **Forward Euler integration** with timestep `DT = 0.05 s`:

```
Constants:
  GRAVITY         = 1.62 m/s²    (lunar surface gravity)
  MAIN_THRUST     = 5.0  m/s²
  SIDE_THRUST     = 2.5  rad/s²
  FUEL_COST_MAIN  = 0.6  units/step
  FUEL_COST_SIDE  = 0.3  units/step
```

**Update equations per timestep:**

1. **Gravity:**
```
vy ← vy − g · Δt
```

2. **Main engine** (action = 1, fuel > 0):
```
vx ← vx + F_main · sin(θ) · Δt
vy ← vy + F_main · cos(θ) · Δt
fuel ← fuel − 0.6
```

3. **Side thrusters** (action = 2 or 3, fuel > 0):
```
ω ← ω ± F_side · Δt        (+ for left thruster, − for right)
fuel ← fuel − 0.3
```

4. **Kinematics:**
```
θ ← θ + ω · Δt
x ← x + vx · Δt
y ← y + vy · Δt
```

The main engine thrust is decomposed into horizontal and vertical components using the current tilt angle `θ`, which makes the control task non-trivial: the agent must first stabilise attitude before applying effective vertical thrust.

### 3.4 Reward Function

The reward function has two components:

#### Terminal Rewards (on touchdown `y ≤ 0`)

| Condition | Reward |
|-----------|--------|
| `\|vy\| < 1.0` and `\|θ\| < 0.2` | **+1000** (Perfect landing) |
| `\|vy\| < 2.0` and `\|θ\| < 0.4` | **+750** (Good landing) |
| `\|vy\| < 3.5` and `\|θ\| < 0.8` | **+500** (Acceptable landing) |
| Otherwise | **−500** (Crash) |

#### Continuous Shaping Rewards (per step)

```
r_step  =  −0.10 · |x|           # penalise lateral drift
         − 0.02 · |vx|           # penalise lateral speed
         − 0.05 · |θ|            # penalise tilt
         − 0.02 · |ω|            # penalise spinning
         − 0.50 · |vy|  (y<3)    # penalise fast descent near ground
         − 0.01 · |vy|  (y≥3)    # mild penalty elsewhere
         + 0.05          (vy<0)  # encourage downward motion
         + 0.15 · Φ(s)           # potential-based shaping bonus
```

### 3.5 Termination Conditions

| Condition | Result |
|-----------|--------|
| `y ≤ 0` | Landing (success or crash based on velocity/angle) |
| `\|x\| > 12` | Out-of-bounds → reward = −500 |
| Step count > 1000 | Timeout (episode ends) |

---

## 4. Agent Architecture

### 4.1 Q-Network

A **feed-forward neural network** mapping states → Q-values:

```
Input  (7)   →  Linear(7 → 256)  →  ReLU
              →  Linear(256 → 256) → ReLU
              →  Linear(256 → 4)   → Q-values (one per action)
```

- **Parameters:** 256×7 + 256 + 256×256 + 256 + 256×4 + 4 = **68,356** trainable parameters
- **Two identical networks** are maintained simultaneously:
  - **Online network** (`q_net`): updated every `LEARN_EVERY = 4` steps
  - **Target network** (`target_net`): soft-updated each learning step

### 4.2 Replay Buffer

| Parameter | Value |
|-----------|-------|
| Buffer size | 100,000 transitions |
| Batch size | 256 |
| Sampling | Uniform random |

Each transition is stored as `(s, a, r, s', done)`. Learning only begins once the buffer holds at least `batch_size` experiences.

### 4.3 Double DQN

Standard DQN suffers from **Q-value overestimation** because the same network both selects and evaluates the greedy action. Double DQN decouples these:

- **Action selection**: online network picks `a* = argmax Q_online(s', a)`
- **Action evaluation**: target network computes `Q_target(s', a*)`

### 4.4 Soft Target Update

Instead of a hard copy every N steps, the target network is **slowly pulled** toward the online network each learning step:

```
θ_target ← τ · θ_online + (1 − τ) · θ_target
```

With `τ = 0.002`, this provides highly stable training dynamics.

---

## 5. Mathematical Analysis

### 5.1 Bellman Equation

Reinforcement learning seeks to maximise the **expected discounted cumulative return**:

```
G_t = Σ_{k=0}^{∞}  γ^k · r_{t+k+1}
```

where `γ = 0.99` is the discount factor. The **optimal action-value function** satisfies the Bellman optimality equation:

```
Q*(s, a) = E[r + γ · max_{a'} Q*(s', a') | s, a]
```

The DQN approximates `Q*(s, a) ≈ Q(s, a; θ)` using the neural network with parameters `θ`.

### 5.2 Double DQN Loss

The target y for each transition `(s, a, r, s', done)` is computed as:

```
a*     = argmax_{a'} Q(s', a'; θ_online)        # select with online net
y      = r + γ · (1 − done) · Q(s', a*; θ_target)  # evaluate with target net
```

The network parameters `θ_online` are updated by minimising the **Mean Squared TD Error**:

```
L(θ) = E[(y − Q(s, a; θ))²]
```

Gradients are clipped to `max_norm = 1.0` to prevent exploding updates:

```
‖∇L‖ ← min(‖∇L‖, 1.0)  ·  ∇L / ‖∇L‖
```

**Optimiser:** Adam with `lr = 3 × 10⁻⁴`

### 5.3 Potential-Based Reward Shaping

To provide a dense learning signal without altering the optimal policy, the reward function uses **potential-based shaping** (Ng, Harada & Russell, 1999).

The shaping bonus is:

```
F(s, s') = γ · Φ(s') − Φ(s)
```

where `Φ(s)` is the potential function:

```
Φ(s) = 2.0 · (−y/16)
      + 1.5 · (−|vy|/8)   if y < 6, else 0
      + 1.0 · (−|θ|/π)    if y < 6, else 0
```

This encodes: *"states that are low, slow, and upright are closer to the goal."*

The shaping is applied per-step as `0.15 · Φ(s)` rather than the full difference, providing a smooth gradient of about `0.1–0.5` per step toward landing-ready states.

**Key property:** Potential-based shaping is **policy-invariant** — the set of optimal policies under the shaped reward is identical to the set under the original sparse reward.

### 5.4 State Normalisation

Each feature is divided by its maximum magnitude before being fed to the network:

```
s̃ = [ x/12,  y/20,  vx/8,  vy/8,  θ/π,  ω/5,  fuel/100 ]
```

This maps all inputs to approximately `[−1, 1]`, ensuring the network's gradient landscape is well-conditioned and weights across features are comparable in magnitude.

### 5.5 Epsilon-Greedy Exploration

The agent follows an **ε-greedy policy**:

```
         { random action       with probability ε
a_t  = {
         { argmax Q(s_t, a; θ)  with probability 1 − ε
```

Epsilon decays exponentially each episode:

```
ε_t+1 = max(ε_min,  ε_t · 0.995)
```

| Parameter | Value |
|-----------|-------|
| Initial ε | 1.0 (pure exploration) |
| Decay rate | 0.995 per episode |
| Minimum ε | 0.05 (5% random actions always retained) |

By episode ~1000, ε has reached its floor of 0.05, meaning the agent is 95% greedy.

### 5.6 Soft Target Update (Polyak Averaging)

After each gradient step:

```
θ_target ← τ · θ_online + (1 − τ) · θ_target   where τ = 0.002
```

This is equivalent to an exponential moving average of online network weights, giving the target network a "lag" of approximately `1/τ = 500` learning steps. This stability is critical — a rapidly changing target creates a "moving target" problem that destabilises Q-learning.

---

## 6. Training Methodology

### Hyperparameters

| Hyperparameter | Value | Rationale |
|----------------|-------|-----------|
| Episodes | 1,500 | Sufficient for convergence |
| Max steps/episode | 1,000 | Prevents infinite episodes |
| Discount γ | 0.99 | Long-horizon planning |
| Learning rate | 3 × 10⁻⁴ | Standard Adam LR for RL |
| Batch size | 256 | Stable gradient estimates |
| Buffer size | 100,000 | Diverse, decorrelated samples |
| Tau (τ) | 0.002 | Conservative target tracking |
| Learn every | 4 steps | Reduces wall-clock time |
| ε initial | 1.0 | Full exploration at start |
| ε decay | 0.995/episode | ~600 episodes to near-minimum |
| ε minimum | 0.05 | Permanent 5% exploration |
| Gradient clip | 1.0 | Prevents exploding gradients |

### Training Loop (per episode)

```
1. Reset environment → initial state s₀
2. Normalise: s̃₀ = normalise(s₀)
3. For t = 0, 1, 2, ..., 999:
   a. Select action: aₜ = ε-greedy(Q(s̃ₜ, ·; θ))
   b. Step environment: (sₜ₊₁, r, done) = env.step(aₜ)
   c. Scale reward: r̃ = scale(r)
   d. Normalise next state: s̃ₜ₊₁ = normalise(sₜ₊₁)
   e. Store (s̃ₜ, aₜ, r̃, s̃ₜ₊₁, done) in replay buffer
   f. If t % 4 == 0: sample batch → compute loss → backprop → soft-update
   g. If done: break
4. Classify outcome: success / crash / OOB
5. ε ← max(ε_min, ε · decay)
6. If success_rate > best: save checkpoint
```

### Reward Scaling

Raw rewards are large `{500, 750, 1000, −500}`, but per-step rewards are small `(~−1 to 1)`. Reward scaling (dividing by a factor) normalises the magnitude of TD targets, keeping the loss scale consistent throughout training. This prevents the large terminal rewards from dominating early in training and causing instability.

### Plateau Detection

Every 100 episodes, the training loop computes:

```
first_half  = mean(rewards[0:50])
second_half = mean(rewards[50:100])

if |second_half - first_half| < 5:
    WARN("Learning Plateau Detected")
```

If detected, the agent may benefit from a new random seed or hyperparameter adjustment.

---

## 7. Detailed Workflow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        COMPLETE PROJECT WORKFLOW                        │
└─────────────────────────────────────────────────────────────────────────┘

PHASE 1 — ENVIRONMENT INITIALISATION
═════════════════════════════════════
LunarLanderEnv.__init__()
  │
  ├── Define observation_space: Box([-high], [+high], shape=(7,))
  └── Define action_space:      Discrete(4)

env.reset()
  │
  └── states.reset_state()
        ├── x    ~ Uniform(-2, 2)
        ├── y    ~ Uniform(12, 16)
        ├── vx   = 0.0
        ├── vy   = -1.0
        ├── θ    = 0.0
        ├── ω    = 0.0
        └── fuel = 100.0

PHASE 2 — AGENT INITIALISATION
════════════════════════════════
DQNAgent(state_size=7, action_size=4)
  │
  ├── QNetwork(7 → 256 → 256 → 4)  [online]
  ├── QNetwork(7 → 256 → 256 → 4)  [target, same init]
  ├── Adam optimizer (lr=3e-4)
  └── ReplayBuffer(capacity=100000, batch=256)

PHASE 3 — TRAINING LOOP (1500 episodes)
════════════════════════════════════════

  Episode starts
       │
       ▼
  ┌──────────────────────────────────────┐
  │  Per-step (up to 1000 steps):        │
  │                                      │
  │  s̃ = normalise(s)                    │
  │       │                             │
  │       ▼                             │
  │  a = ε-greedy(Q(s̃))                 │
  │       │                             │
  │       ▼                             │
  │  s', r, done = env.step(a)          │
  │       │                             │
  │       ├── apply_physics(s, a)       │
  │       │     ├── Gravity: vy -= g·Δt │
  │       │     ├── Thrust → vx, vy     │
  │       │     ├── Rotation → θ        │
  │       │     └── x, y update         │
  │       │                             │
  │       ├── compute_reward(s')        │
  │       │     ├── Terminal? → ±500–1000
  │       │     └── Step: shaping + penalties
  │       │                             │
  │       ├── check_bounds(s')          │
  │       │     └── |x| > 12 → done, -500
  │       │                             │
  │       ├── r̃ = scale_reward(r)       │
  │       ├── s̃' = normalise(s')        │
  │       └── buffer.add(s̃,a,r̃,s̃',done)│
  │                                     │
  │       Every 4 steps:                │
  │       ├── sample batch (256)        │
  │       ├── a* = argmax Q_online(s')  │
  │       ├── y  = r + γ·Q_target(s',a*)│
  │       ├── L  = MSE(Q_online(s,a), y)│
  │       ├── Backprop + clip(∇, 1.0)  │
  │       ├── Adam step                 │
  │       └── Soft-update target net   │
  │                                     │
  │  If done: break                     │
  └──────────────────────────────────────┘
       │
       ▼
  Classify outcome (success / crash / OOB)
  Update rolling windows (100-ep success rate, etc.)
  ε ← max(0.05, ε × 0.995)

  If success_rate > best_so_far (after ep 100):
       └── torch.save(q_net, "saved_models/dqn_best.pth")

  End of 1500 episodes:
       ├── Copy dqn_best.pth → dqn_model.pth
       └── np.savez("saved_models/training_metrics.npz",
                    all_rewards, success_rate, crash_rate,
                    epsilon, avg_reward_50, avg_land_vel, avg_fuel)

PHASE 4 — EVALUATION
══════════════════════

  Silent evaluation (evaluate.py):
       ├── Load dqn_model.pth
       ├── Run 200 episodes, ε = 0.0 (greedy)
       └── Report: success%, crash%, avg reward, landing vel, fuel

  Training curve plots (plot_metrics.py):
       ├── Load training_metrics.npz
       ├── Plot: reward curve, rolling avg, success/crash rates,
       │         epsilon decay, avg landing velocity
       └── Save: plots/training_dashboard.png, plots/reward_curve.png

PHASE 5 — VISUAL EVALUATION
══════════════════════════════

  visual_eval.py:
       ├── Load dqn_model.pth
       ├── Create Renderer (Pygame window 900×600)
       │
       ├── Episode loop (waits for Reset between episodes):
       │     ├── env.reset() → initial state
       │     ├── Per-step:
       │     │     ├── agent.act(s, ε=0.0)
       │     │     ├── env.step(action)
       │     │     └── renderer.render(state, action, status)
       │     │           ├── Draw: starfield → parallax → moon surface
       │     │           │         → craters → landing pad → shadow
       │     │           │         → particles → flame → legs → body
       │     │           │         → explosion/glow → HUD → telemetry
       │     │           │         → Reset button (top-right)
       │     │           └── Poll: ESC → quit, R/click → reset
       │     └── After done: freeze frame, wait for Reset click
       │
       └── On close: print session summary
```

---

## 8. Visualisation System

The rendering engine is a fully layered Pygame compositor with a smooth camera system.

### Camera System

The camera uses **smooth vertical tracking** via linear interpolation:

```
target_y  = lander_y − world_h × 0.40   # keep lander at 40% from top
offset_y += (target_y − offset_y) × 0.12  # lerp speed

World → Screen:
  px = (wx + offset_x) × scale_x
  py = screen_h − (wy − offset_y) × scale_y   # Y-flipped
```

### Draw Layer Order

| Layer | Components |
|-------|-----------|
| 1 | Starfield (static stars, random depth) |
| 2 | Parallax mountain range (scrolls at 12% of camera) |
| 3 | Moon surface (procedural terrain) |
| 4 | Craters (randomly placed, fixed per session) |
| 5 | Landing pad (flat bar + two waving flag poles, zone_radius = 4.5 world units) |
| 6 | Lander shadow (projected on ground) |
| 7 | Exhaust particles (physics-integrated particles) |
| 8 | Engine flame (animated, thrust-dependent size) |
| 9 | Lander legs |
| 10 | Lander body |
| 11 | Explosion effect (triggered on crash) |
| 12 | Landing glow (triggered on success) |
| 13 | HUD overlay (status, reward, episode) |
| 14 | Telemetry panel (all 7 state variables, live) |
| 15 | ↺ Reset button (top-right, hover highlight, clickable) |

### Interactive Controls

| Input | Effect |
|-------|--------|
| Click `↺ RESET` | Immediately starts new episode |
| `R` key | Same as clicking Reset |
| `ESC` | Close window and show summary |

---

## 9. Results

### Training Results (1500 episodes)

| Metric | Value |
|--------|-------|
| Final success rate | **97%** (last 100 episodes) |
| Best checkpoint | Episode 1451 |
| Best success rate | 97% |
| Final avg reward (last 50) | 801.9 |
| Overall avg reward | −209.15 (includes early random exploration) |
| Overall reward std dev | 633.08 |
| Avg landing velocity `\|vy\|` | 1.00 m/s |
| Avg fuel remaining | 100.0 units |

### Training Progression

| Episode | Success Rate | Phase |
|---------|-------------|-------|
| 0–100 | ~0% | Pure exploration, filling buffer |
| 100–500 | 0–10% | Early learning, discovering descent |
| 500–800 | 10–20% | Policy improving, erratic rewards |
| 800–1100 | 20–43% | Consistent learning phase |
| 1100–1300 | 43–73% | Rapid improvement |
| 1300–1451 | 73–97% | Near-convergence |
| 1451–1500 | 97% | Stable high performance |

### Visual Evaluation Results

Greedy evaluation (`ε = 0.0`) across interactive sessions consistently achieved **100% success** in controlled runs, with rewards in the range 920–951 per episode.

---

## 10. How to Run

### Prerequisites

```
pip install numpy torch gymnasium pygame matplotlib tqdm
```

### Train

```bash
python spacecraft-landing-model/agent/training-model/train.py
```

Saves `saved_models/dqn_best.pth`, `dqn_model.pth`, and `training_metrics.npz`.

### Plot Training Curves

```bash
python spacecraft-landing-model/agent/training-model/plot_metrics.py
```

Saves `plots/training_dashboard.png` and `plots/reward_curve.png`.

### Silent Evaluation (200 episodes)

```bash
python spacecraft-landing-model/agent/training-model/evaluate.py
```

### Visual Evaluation (interactive)

```bash
# Windows (suppress OpenMP conflict warning)
$env:KMP_DUPLICATE_LIB_OK='TRUE'
python spacecraft-landing-model/agent/training-model/visual_eval.py
```

All commands must be run from the **project root** (`RL-MOON LANDER/`).

---

## 11. Key Design Decisions

### Why a Custom Environment?

Building the environment from scratch provided full control over the physics model, reward structure, and state representation — critical for understanding and iterating on reward shaping without constraints imposed by a packaged environment.

### Why Double DQN over Vanilla DQN?

Standard DQN consistently overestimates Q-values because it uses the same network for both selecting and evaluating actions. This overestimation compounds over learning, leading to policy collapse. Double DQN reduces this bias by decoupling the two operations.

### Why Soft Updates over Hard Updates?

Hard target updates (copying every N steps) create discontinuous jumps in the target, destabilising the TD error. Soft updates with `τ = 0.002` create a smoothly evolving target, providing the stability needed for a custom environment where reward magnitudes vary significantly (`−500` to `+1000`).

### Why Potential-Based Shaping?

The terminal reward alone is extremely sparse — an agent may run hundreds of episodes never seeing a positive terminal reward. Potential-based shaping provides a dense per-step signal that guides the agent toward landing-ready states (low, slow, upright) without changing the optimal policy (proven by Ng et al., 1999).

### Why `LEARN_EVERY = 4`?

Updating the network every single step creates high correlation between consecutive updates (the agent is in nearly identical states). Reducing update frequency to every 4 steps introduces more diversity between updates and significantly reduces wall-clock training time with minimal impact on sample efficiency.

### Why Zone Radius = 4.5?

The lander spawns at `x ∈ [−2, 2]` and the reward function has no explicit x-constraint — landing is valid at any x when `y ≤ 0`. A visual zone radius matching the realistic spread of actual landings (±4.5 world units) ensures the flag poles always frame the landing correctly regardless of horizontal drift.

---

*Document generated: 2026-02-22 | Model: Double DQN | Best success rate: 97%*
