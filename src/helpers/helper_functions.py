# TODO: Module Docstring

# ------------------------------
# External Imports
# ------------------------------
import json
import random
import numpy as np
from pathlib import Path
from typing import List, Optional
from beartype import beartype

# ------------------------------
# Imports from Own Modules
# ------------------------------

# ------------------------------
# Hyperparameters / Gloabal Variables
# ------------------------------
_GRID_ICONS = {"O": "⬜", "X": "🚧", "P": "🏃", "B": "💥"}

_THIS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _THIS_DIR.parent.parent
_RESULTS_PATH = _REPO_ROOT / "evaluation" / "results.json"

# Load possible predefined obstacle rows -> to avoid impossible tracks
with open(_THIS_DIR / "obstacle_rows.json", "r") as f:
    OBSTACLE_ROWS = json.load(f)

# ------------------------------
# Helper Functions
# ------------------------------

@beartype
def _position_to_number(position_char: str) -> int:
    # TODO: Docstring
    if position_char == "L":
        return 0
    elif position_char == "C":
        return 1
    elif position_char == "R":
        return 2
    else:
        raise ValueError("Position (char) can only be 'L', 'C', or 'R'.")

@beartype
def _number_to_position(position_num: int) -> str:
    # TODO: Docstring
    if position_num == 0:
        return "L"
    elif position_num == 1:
        return "C"
    elif position_num == 2:
        return "R"
    else:
        raise ValueError("Position (num) can only be 0, 1, or 2.")

@beartype
def _clear_grid() -> List[List[str]]:
    # TODO: Docstring
    grid = []
    for i in range(10):
        grid.append(["O"] * 3)
    return grid

@beartype
def _print_grid(grid: List[List[str]]) -> None:
    # TODO: Docstring
    for row in grid:
        print(" ".join(_GRID_ICONS[cell] for cell in row))

@beartype
def _find_player_on_grid(grid: List[List[str]]) -> str:
    # TODO: Docstring
    l = len(grid[0])
    for position in range(l):
        if grid[-1][position] == "P":
            return _number_to_position(position)
    
    raise ValueError("Player either not in the game anymore or not in the players lane.")

@beartype
def _comp_new_position(curr_pos: str, action: str) -> str:
    # TODO: Docstring
    if action == "L":
        action_num = -1
    elif action == "S":
        action_num = 0
    else:
        action_num = 1
    
    new_pos_num = _position_to_number(curr_pos) + action_num

    return _number_to_position(new_pos_num)

@beartype
def _is_crashed(grid: List[List[str]], new_position: int) -> bool:
    # TODO: Docstring
    if grid[-2][new_position] == "X":
        return True
    else:
        return False

@beartype
def _create_obstacle_row(grid: List[List[str]]) -> List[str]:
    # TODO: Docstring
    
    # Retrieve top two rows of current grid
    top_2_rows = grid[:2]

    num_options = len(OBSTACLE_ROWS[str(top_2_rows)])

    obstacle_row = OBSTACLE_ROWS[str(top_2_rows)][random.randint(0, num_options - 1)]

    return obstacle_row.copy()

@beartype
def _move_grid(grid: List[List[str]], new_obstacles: List[str], player_pos: int) -> List[List[str]]:
    # TODO: Docstring
    for row in range(len(grid) - 1, 0, -1):
        grid[row] = grid[row-1]

    grid[0] = new_obstacles

    # Reinsert player
    grid[-1][player_pos] = "P"

    return grid

@beartype
def _nearest_obstacle(grid: List[List[str]], lane: str, num: int) -> Optional[int]:
    # TODO: Docstring
    lane_num = _position_to_number(lane)
    for row in range(len(grid) - 2, -1, -1): # only looking at rows ahead
        if grid[row][lane_num] == "X":
            num -= 1
            if num == 0:
                return len(grid) - 1 - row
    
    return None

@beartype
def _get_observation(grid: List[List[str]], new_pos: int) -> List[int | float]:
    # TODO: Docstring
    observation = []
    for lane in ["L", "C", "R"]:
        for num in [1, 2]:
            dist = _nearest_obstacle(grid, lane, num)
            observation.append(dist if dist is not None else np.inf)
    observation.append(new_pos)

    return observation

@beartype
def _get_observation_failed_game(grid: List[List[str]], new_pos: int) -> List[int | float]:
    # TODO: Docstring
    observation = _get_observation(grid, new_pos)
    for i in range(len(observation) - 1): # last item in the observation is the current position
        if observation[i] == np.inf:
            pass
        else:
            observation[i] -= 1
    
    return observation

@beartype
def _compute_stats(array: List[int]) -> tuple[int, int, float, float]:
    # TODO Docstring
    mean = np.mean(array)
    std = np.std(array)
    low = min(array)
    high = max(array)

    return low, high, mean, std

@beartype
def _print_stats(rewards: List[int], crashed_oob: int, crashed_obst: int) -> None:
    # TODO: Docstring
    low, high, mean, std = _compute_stats(rewards)
    n = len(rewards)

    print(f"Episodes run:          {n}")
    print(f"Avg survival (reward): {mean:.2f} +- {std:.2f}")
    print(f"Best episode:          {high}")
    print(f"Worst episode:         {low}")
    print("-" * 40)
    print(f"Crashed into wall:     {crashed_oob:>4} ({crashed_oob / n:.1%})")
    print(f"Crashed into obstacle: {crashed_obst:>4} ({crashed_obst / n:.1%})")
    print("=" * 40)

@beartype
def _persist_stats(key: str, rewards: List[int], crashed_oob: int, crashed_obst: int) -> None:
    # TODO: Docstring
    low, high, mean, std = _compute_stats(rewards)
    n = len(rewards)

    # Initialize stats dict
    stats_dict = {}

    # Populate stats dict
    stats_dict["episodes_run"] = n
    stats_dict["Avg_survival_reward"] = f"{mean:.2f} +- {std:.2f}"
    stats_dict["Best episode"] = high
    stats_dict["Worst episode"] = low
    stats_dict["Crashed into wall"] = f"{crashed_oob:>4} ({crashed_oob / n:.1%})"
    stats_dict["Crashed into obstacle"] = f"{crashed_obst:>4} ({crashed_obst / n:.1%})"

    try:
        with open(_RESULTS_PATH, "r") as f:
            all_results = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        all_results = {}

    all_results[key] = stats_dict

    with open(_RESULTS_PATH, "w") as f:
        json.dump(all_results, f, indent=4)
