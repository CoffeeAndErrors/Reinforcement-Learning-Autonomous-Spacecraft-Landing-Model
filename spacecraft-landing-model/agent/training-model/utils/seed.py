import random
import numpy as np
import torch

def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)

def seed_env(env, seed):
    # env.seed(seed) # gym.Env.seed() is deprecated in newer versions, might need to use reset(seed=seed)
    env.action_space.seed(seed)
    return env