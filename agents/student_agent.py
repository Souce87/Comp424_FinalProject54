"""Student agent: edit ONLY this file."""
from agents.agent import Agent
from store import register_agent
from helpers import (Move, get_valid_moves, execute_move, check_winner,
                     check_endgame, random_move, copy_state, top_view, LINES)
from constants import *
import numpy as np
import time

@register_agent("student_agent")          # do not change this string
class StudentAgent(Agent):
    def __init__(self):
        """Set up your agent. This runs once per game, before the first move, and must finish
        within INIT_TIME_LIMIT seconds."""
        super().__init__()
        self.name = "StudentAgent"

    def evaluate(self, board, player, opponent):
        """Score position for player, higher score=better """
        owners, sizes = top_view(board)    # who own top piece each cell with size
        score = 0

        #look every possible winning line
        for line in LINES[WIN_LENGTH]:
            my_pieces = 0   # my top piece line
            opp_pieces = 0  # opponent top pieces line
            has_obstacle = False

            for (r, c) in line:
                owner = owners[r][c]
                if owner == OBSTACLE:
                    has_obstacle = True
                elif owner == player:
                    my_pieces += 1
                elif owner == opponent:
                    opp_pieces += 1

            if has_obstacle:
                continue #black square no possible line

            if my_pieces > 0 and opp_pieces == 0:
                score += 10 ** (my_pieces - 1)  # 1 piece = 1, 2 pieces = 10, 3 pieces = 100
            elif opp_pieces > 0 and my_pieces == 0:
                score -= 10 ** (opp_pieces - 1) # same but for opponent

        # large piece cant be covered so worth more
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if sizes[r][c] == LARGE:
                    if owners[r][c] == player:
                        score += 2
                    else:
                        score -= 2

        return score

    
    def step(self, board, reserves, player, opponent):
        """Return the Move you want to play.

        Takes: board, reserves - your own copies of the current position.
               player, opponent - your player number (1 or 2) and the other one.
        Agent.step in agents/agent.py explains each argument and the time limit.
        """
        start = time.perf_counter()
        moves = get_valid_moves(board, reserves, player)

        # if move win then play it
        for mv in moves:
            b, r = copy_state(board, reserves)
            execute_move(b, r, player, mv)
            if check_winner(b, player) == player:
                return mv
            

        for mv in moves:
            if time.perf_counter() - start > STEP_TIME_LIMIT - 0.05:
                break
            b, r = copy_state(board, reserves)
            execute_move(b, r, player, mv)

            for om in get_valid_moves(b, r, opponent):
                b2, r2 = copy_state(b, r)
                execute_move(b2, r2, opponent, om)
                if check_winner(b2, opponent) == opponent:
                    break  #opponent has a winning move, so we break to try next player move
            else:
                return mv  # no break means this move is safe
            
        # else play random move legal
        
        # ALLOW_MOVES and WIN_LENGTH (from constants) are the rule flags of this game.
        # helpers.get_valid_moves / check_winner already respect them; your own
        # move generator and evaluation function must too.
        # TODO: replace with your search. Keep (time.perf_counter() - start) < STEP_TIME_LIMIT - margin.
        return random_move(board, reserves, player)
