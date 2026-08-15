# TODO: Module Docstring

# ------------------------------
# External Imports
# ------------------------------
import sys
import random
from pathlib import Path
from tqdm import tqdm

# ------------------------------
# Imports from Own Modules
# ------------------------------
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.environment.runner_env import SubwaySurferEnv
import helpers.helper_functions as hf

# ------------------------------
# Hyperparameters / Global Variables
# ------------------------------
N = 5000 # play N rounds
REWARDS = []
CRASHED_OOB = 0 # Times the player crashed into the side (Out of Bounce)
CRASHED_OBST = 0 # Times the player crashed into an obstacle
KEY = "random_baseline" # key for storing the stats in the json


# ------------------------------
# Playing the game
# ------------------------------

# Initialize the game
env = SubwaySurferEnv()

for round in tqdm(range(N), desc="Random-agent baseline", unit="run"):

    # Start the game
    observation, done, info = env.reset()
    total_reward = 0

    while not done:

        # Strategy for random baseline:
        action = random.choice(["L", "S", "R"])

        # Execute next step
        observation, reward, done, info = env.step(action)

        # Add reward
        total_reward += reward

    # Store total reward of this game in array for later statistics
    REWARDS.append(total_reward)

    # Store crash reason
    if info["crash_reason"] == "Crashed into the side":
        CRASHED_OOB += 1
    else:
        CRASHED_OBST += 1

hf._print_stats(REWARDS, CRASHED_OOB, CRASHED_OBST)
hf._persist_stats(KEY, REWARDS, CRASHED_OOB, CRASHED_OBST)