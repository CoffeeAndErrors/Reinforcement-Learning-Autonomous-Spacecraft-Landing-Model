import torch
import torch.nn.functional as F
import torch.optim as optim
import numpy as np
from .q_network import QNetwork
from .replay_buffer import ReplayBuffer

class DQNAgent:
    def __init__(self, state_size, action_size):

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.q_net = QNetwork(state_size, action_size).to(self.device)
        self.target_net = QNetwork(state_size, action_size).to(self.device)

        self.optimizer = optim.Adam(self.q_net.parameters(), lr=3e-4)

        self.buffer = ReplayBuffer()

        self.gamma = 0.99
        self.tau = 0.002

        self.action_size = action_size

    def act(self, state, eps):
        if np.random.rand() < eps:
            return np.random.randint(self.action_size)

        state = torch.FloatTensor(state).unsqueeze(0).to(self.device)
        with torch.no_grad():
            q_values = self.q_net(state)

        return torch.argmax(q_values).item()

    def learn(self):
        if len(self.buffer) < self.buffer.batch_size:
            return

        states, actions, rewards, next_states, dones = self.buffer.sample()

        states = torch.FloatTensor(states).to(self.device)
        actions = torch.LongTensor(actions).unsqueeze(1).to(self.device)
        rewards = torch.FloatTensor(rewards).unsqueeze(1).to(self.device)
        next_states = torch.FloatTensor(next_states).to(self.device)
        dones = torch.FloatTensor(dones).unsqueeze(1).to(self.device)

        q_current = self.q_net(states).gather(1, actions)

        with torch.no_grad():
            # ── Double DQN ──
            # Action selection: online network picks best action
            best_actions = self.q_net(next_states).argmax(1).unsqueeze(1)
            # Action evaluation: target network evaluates that action
            q_next = self.target_net(next_states).gather(1, best_actions)
            q_target = rewards + self.gamma * q_next * (1 - dones)

        loss = F.mse_loss(q_current, q_target)

        self.optimizer.zero_grad()
        loss.backward()

        # ── Gradient clipping ──
        torch.nn.utils.clip_grad_norm_(self.q_net.parameters(), max_norm=1.0)

        self.optimizer.step()

        # Soft update
        for target_param, local_param in zip(self.target_net.parameters(),
                                             self.q_net.parameters()):
            target_param.data.copy_(
                self.tau * local_param.data + (1.0 - self.tau) * target_param.data
            )