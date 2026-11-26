"""Student agent: edit ONLY this file."""
from agents.agent import Agent
from store import register_agent
from helpers import (Move, get_valid_moves, execute_move, check_winner,
                     check_endgame, random_move, copy_state, top_view)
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
