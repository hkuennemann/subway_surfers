# TODO: Module Docstring

# ------------------------------
# External Imports
# ------------------------------
import os
import sys
import time
import random
from pathlib import Path

# ------------------------------
# Imports from Own Modules
# ------------------------------
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.environment.runner_env import SubwaySurferEnv
import helpers.helper_functions as hf

# ------------------------------
# Playing the game
# ------------------------------

# Initialize the game
env = SubwaySurferEnv()

# Start the game
done = False

while not done:

    # Strategy (to be filled later):
    action = random.choice(["L", "S", "R"])
    # action = random.choice(["S", "S", "S"])

    # Execute next step
    observation, reward, done, info = env.step(action)

    if not done:
        # Print current grid
        os.system("cls" if os.name == "nt" else "clear")
        print("+++++++++++++++++")
        print(observation)
        print("+++++++++++++++++")
        hf._print_grid(env.grid)
        print(f"== Action: {action} ==")

        # Wait 1 second for the next step
        time.sleep(3)

# Render one final frame with an explosion at the crash site
new_obstacles = hf._create_obstacle_row(env.grid)
env.grid = hf._move_grid(env.grid, new_obstacles, info["crash_lane"])
env.grid[-1][info["crash_lane"]] = "B"

os.system("cls" if os.name == "nt" else "clear")
print("+++++++++++++++++")
print(observation)
print("+++++++++++++++++")
hf._print_grid(env.grid)
print(f"== 💥 Crashed on action: {action} ==")