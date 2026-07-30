import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Categorical

class BluePolicyNetwork(nn.Module):
    def __init__(self, input_dim, hidden_dim=64):
        super(BluePolicyNetwork, self).__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_dim, 2)  # 2 Actions: 0 (Allow), 1 (Block)
        
    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        return torch.softmax(x, dim=-1)

class BlueAgent:
    def __init__(self, input_dim, lr=0.01):
        self.policy = BluePolicyNetwork(input_dim)
        self.optimizer = optim.Adam(self.policy.parameters(), lr=lr)
        self.log_probs = []
        self.rewards = []
        
    def select_action(self, state):
        probs = self.policy(state)
        m = Categorical(probs)
        action = m.sample()
        self.log_probs.append(m.log_prob(action))
        return action.item()
        
    def update_policy(self):
        if not self.rewards:
            return
            
        # Discounted rewards could be added here, but for contextual bandits 
        # (immediate reward per payload), simple policy gradient is sufficient.
        policy_loss = []
        for log_prob, reward in zip(self.log_probs, self.rewards):
            policy_loss.append(-log_prob * reward)
            
        self.optimizer.zero_grad()
        policy_loss = torch.stack(policy_loss).sum()
        policy_loss.backward()
        self.optimizer.step()
        
        del self.log_probs[:]
        del self.rewards[:]
