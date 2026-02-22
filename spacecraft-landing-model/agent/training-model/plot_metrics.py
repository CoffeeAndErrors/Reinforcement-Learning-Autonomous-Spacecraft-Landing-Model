"""
plot_metrics.py  –  Visualise training curves saved by train.py.

Reads:  saved_models/training_metrics.npz
Saves:  plots/training_dashboard.png
        plots/reward_curve.png

Run from the project root:
    python spacecraft-landing-model/agent/training-model/plot_metrics.py
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# ── Config ────────────────────────────────────────────────────────────────────
METRICS_PATH = "saved_models/training_metrics.npz"
OUTPUT_DIR   = "plots"
SMOOTH       = 50      # rolling-average window (episodes)

# ── Dark theme ────────────────────────────────────────────────────────────────
BG     = "#0d1117"
PANEL  = "#161b22"
ACCENT = "#58a6ff"
GREEN  = "#3fb950"
RED    = "#f85149"
YELLOW = "#e3b341"
PURPLE = "#bc8cff"
ORANGE = "#ffa657"
MUTED  = "#8b949e"
WHITE  = "#e6edf3"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor":   PANEL,
    "axes.edgecolor":   MUTED,
    "axes.labelcolor":  WHITE,
    "xtick.color":      MUTED,
    "ytick.color":      MUTED,
    "text.color":       WHITE,
    "grid.color":       "#21262d",
    "grid.linestyle":   "--",
    "grid.linewidth":   0.6,
    "font.family":      "DejaVu Sans",
    "font.size":        10,
})

def smooth(arr, w):
    """Rolling mean — returns same length as arr (edge-padded)."""
    return np.convolve(arr, np.ones(w) / w, mode="same")

def style(ax, title, xlabel="Episode", ylabel="", grid=True):
    ax.set_title(title, color=WHITE, fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=9)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    if grid:
        ax.grid(True, alpha=0.35)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#30363d")

# ╔══════════════════════════════════════════════════════════════════════════╗
#  LOAD
# ╚══════════════════════════════════════════════════════════════════════════╝
if not os.path.exists(METRICS_PATH):
    print(f"[ERROR] Metrics file not found: '{METRICS_PATH}'")
    print("        Run train.py first to generate this file.")
    sys.exit(1)

data = np.load(METRICS_PATH)

rewards      = data["all_rewards"]
success_rate = data["success_rate"]
crash_rate   = data["crash_rate"]
epsilon      = data["epsilon"]
avg_rew50    = data["avg_reward_50"]
avg_vel      = data["avg_land_vel"]
avg_fuel     = data["avg_fuel"]
best_ep      = int(data["best_episode"][0])
best_sr      = float(data["best_success_rate"][0])

episodes = np.arange(1, len(rewards) + 1)

print("=" * 60)
print("  DQN LUNAR LANDER — PLOTTING TRAINING METRICS")
print("=" * 60)
print(f"  Episodes loaded : {len(rewards)}")
print(f"  Best success    : {best_sr:.1f}%  (episode {best_ep})")
print(f"  Avg reward      : {np.mean(rewards):.2f}  ±{np.std(rewards):.2f}")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ╔══════════════════════════════════════════════════════════════════════════╗
#  FIGURE 1 — Full training dashboard (3 × 2 grid)
# ╚══════════════════════════════════════════════════════════════════════════╝
fig = plt.figure(figsize=(20, 14), facecolor=BG)
fig.suptitle(
    "DQN Lunar Lander — Training Dashboard",
    fontsize=18, fontweight="bold", color=WHITE, y=0.98
)
gs = gridspec.GridSpec(
    3, 2, figure=fig,
    hspace=0.45, wspace=0.32,
    left=0.06, right=0.97, top=0.93, bottom=0.06
)

# ── 1. Raw + rolling reward ───────────────────────────────────────────────────
ax1 = fig.add_subplot(gs[0, :])
ax1.fill_between(episodes, rewards, alpha=0.12, color=ACCENT)
ax1.plot(episodes, rewards, color=ACCENT, lw=0.6, alpha=0.4, label="Episode reward")
ax1.plot(episodes, smooth(rewards, SMOOTH), color=ORANGE, lw=2.2,
         label=f"{SMOOTH}-ep rolling avg")
ax1.axhline(np.mean(rewards), color=GREEN, lw=1.2, ls="--",
            label=f"Mean {np.mean(rewards):.0f}")
if best_ep > 0:
    ax1.axvline(best_ep, color=YELLOW, lw=1.2, ls=":",
                label=f"Best checkpoint (ep {best_ep})")
style(ax1, "Training Reward per Episode", ylabel="Total Reward")
ax1.legend(framealpha=0.0, loc="lower right", fontsize=8)

# ── 2. Success & crash rates ──────────────────────────────────────────────────
ax2 = fig.add_subplot(gs[1, 0])
ax2.plot(episodes, success_rate, color=GREEN,  lw=1.0, alpha=0.45)
ax2.plot(episodes, smooth(success_rate, SMOOTH), color=GREEN, lw=2.2,
         label="Success rate")
ax2.plot(episodes, crash_rate, color=RED, lw=1.0, alpha=0.45)
ax2.plot(episodes, smooth(crash_rate, SMOOTH), color=RED, lw=2.2,
         ls="--", label="Crash rate")
ax2.set_ylim(0, 105)
style(ax2, "Success & Crash Rate (100-ep window)", ylabel="Rate (%)")
ax2.legend(framealpha=0.0, fontsize=8)

# ── 3. Avg reward (50-ep) ────────────────────────────────────────────────────
ax3 = fig.add_subplot(gs[1, 1])
ax3.fill_between(episodes, avg_rew50, alpha=0.15, color=PURPLE)
ax3.plot(episodes, avg_rew50, color=PURPLE, lw=1.5, label="Avg reward (last 50)")
ax3.axhline(0, color=MUTED, lw=0.8, ls="--")
style(ax3, "Rolling Avg Reward (50 episodes)", ylabel="Avg Reward")
ax3.legend(framealpha=0.0, fontsize=8)

# ── 4. Epsilon decay ─────────────────────────────────────────────────────────
ax4 = fig.add_subplot(gs[2, 0])
ax4.plot(episodes, epsilon, color=YELLOW, lw=2.0)
ax4.fill_between(episodes, epsilon, alpha=0.15, color=YELLOW)
ax4.set_ylim(0, 1.05)
style(ax4, "Epsilon (Exploration) Decay", ylabel="ε")

# ── 5. Avg landing velocity ───────────────────────────────────────────────────
ax5 = fig.add_subplot(gs[2, 1])
nonzero_mask = avg_vel > 0
if nonzero_mask.any():
    ax5.plot(episodes[nonzero_mask], avg_vel[nonzero_mask],
             color=ACCENT, lw=1.2, alpha=0.6)
    ax5.plot(episodes[nonzero_mask],
             smooth(avg_vel, SMOOTH)[nonzero_mask],
             color=ORANGE, lw=2.0, label="Avg |vy| at landing")
    style(ax5, "Avg Landing Velocity (100-ep window)", ylabel="|vy|")
    ax5.legend(framealpha=0.0, fontsize=8)
else:
    ax5.text(0.5, 0.5, "No successful landings recorded\nduring training.",
             ha="center", va="center", color=MUTED, transform=ax5.transAxes)
    style(ax5, "Avg Landing Velocity (100-ep window)")

out1 = os.path.join(OUTPUT_DIR, "training_dashboard.png")
fig.savefig(out1, dpi=150, bbox_inches="tight", facecolor=BG)
print(f"\n  ✓ Dashboard saved → {out1}")

# ╔══════════════════════════════════════════════════════════════════════════╗
#  FIGURE 2 — Zoomed reward + distribution side-by-side
# ╚══════════════════════════════════════════════════════════════════════════╝
fig2, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(16, 5), facecolor=BG)

# Left: reward curve (same as above but standalone)
ax_l.fill_between(episodes, rewards, alpha=0.12, color=ACCENT)
ax_l.plot(episodes, rewards, color=ACCENT, lw=0.6, alpha=0.4)
ax_l.plot(episodes, smooth(rewards, SMOOTH), color=ORANGE, lw=2.2,
          label=f"{SMOOTH}-ep rolling avg")
ax_l.axhline(np.mean(rewards), color=GREEN, lw=1.2, ls="--",
             label=f"Mean {np.mean(rewards):.0f}")
style(ax_l, "Episode Rewards Over Training", ylabel="Total Reward")
ax_l.legend(framealpha=0.0, fontsize=9)

# Right: reward histogram
ax_r.hist(rewards, bins=40, color=ACCENT, edgecolor=BG, alpha=0.85, linewidth=0.5)
ax_r.axvline(np.mean(rewards),   color=ORANGE, lw=1.5, ls="--",
             label=f"μ = {np.mean(rewards):.0f}")
ax_r.axvline(np.median(rewards), color=GREEN,  lw=1.5, ls=":",
             label=f"med = {np.median(rewards):.0f}")
style(ax_r, "Reward Distribution", xlabel="Total Reward", ylabel="Count")
ax_r.legend(framealpha=0.0, fontsize=9)

fig2.suptitle("Training Reward — Curve & Distribution",
              fontsize=14, fontweight="bold", color=WHITE)
fig2.tight_layout(rect=[0, 0, 1, 0.95])

out2 = os.path.join(OUTPUT_DIR, "reward_curve.png")
fig2.savefig(out2, dpi=150, bbox_inches="tight", facecolor=BG)
print(f"  ✓ Reward curve saved → {out2}")

print("\n" + "=" * 60)
print("  ALL PLOTS SAVED  →  plots/")
print("=" * 60)
