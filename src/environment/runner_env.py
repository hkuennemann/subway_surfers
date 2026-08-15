# TODO: Module Docstring

# ------------------------------
# External Imports
# ------------------------------
import sys
from pathlib import Path
from typing import List, Tuple, Dict, Any
from beartype import beartype

# ------------------------------
# Imports from Own Modules
# ------------------------------
sys.path.append(str(Path(__file__).resolve().parent.parent))

import helpers.helper_functions as hf


class SubwaySurferEnv():
    # TODO: Class Docstring

    def __init__(self):
        self.reset() # Always start with a fresh board

    # ---------------
    # Main Functions
    # ---------------
    @ beartype
    def reset(self) -> Tuple[List[int | float], bool, Dict[str, Any]]:
        # TODO: Docstring
        self.grid = hf._clear_grid() # clear the grid
        player_position = "C" # reinitialize player position
        self.tick_counter = 0 # reset tick counter

        # Spawn player into the game
        player_pos_num = hf._position_to_number(player_position)
        self.grid[-1][player_pos_num] = "P" 

        # Derive starting observation for the agent
        observation = hf._get_observation(self.grid, player_pos_num)

        # Set done to False
        done = False

        # Build info dict
        info = {"tick": self.tick_counter}

        return observation, done, info

    @ beartype
    def step(self, action: str) -> Tuple[List[int | float], int, bool, Dict[str, Any]]:
        # TODO: Docstring
        done = False # Boolean showing whether game is finished
        reward = 0 # How much gain do we get with this step
        observation = [] #What does the agent see (own position and two lanes ahead)
        info = {}

        if action not in ["L", "S", "R"]:
            raise ValueError("Action must be 'L', 'S', or 'R'. Other actions are not accepted.")
        
        # Increase tick counter
        self.tick_counter += 1
        info["tick"] = self.tick_counter
        
        # Find player on the grid
        curr_pos = hf._find_player_on_grid(self.grid)

        # Edge cases -> Illegal moves
        if (curr_pos == "L" and action == "L") or (curr_pos == "R" and action == "R"):
            # Terminate the game
            done = True

            # Log the crash line & reason in the info object
            info["crash_lane"] = hf._position_to_number(curr_pos)
            info["crash_reason"] = "Crashed into the side"

            # Get the observation
            observation = hf._get_observation_failed_game(self.grid, info["crash_lane"])

            return observation, reward, done, info

        # Legal moves
        else:
            new_position_char = hf._comp_new_position(curr_pos, action)
            new_position_num = hf._position_to_number(new_position_char)
            crashed = hf._is_crashed(self.grid, new_position_num)

            if crashed: # Current run ends
                # Terminate the game
                done = True

                # Log the crash line & reason in the info object
                info["crash_lane"] = new_position_num
                info["crash_reason"] = "Crashed into an obstacle"

                # Get the observation
                observation = hf._get_observation_failed_game(self.grid, new_position_num)

                return observation, reward, done, info
            
            else:
                reward = 1
                new_obstacles = hf._create_obstacle_row(self.grid)
                self.grid = hf._move_grid(self.grid, new_obstacles, new_position_num)
        
            # Get the observation
            observation = hf._get_observation(self.grid, new_position_num)

        return observation, reward, done, info
