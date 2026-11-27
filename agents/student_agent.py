"""Student agent: edit ONLY this file."""
from agents.agent import Agent
from store import register_agent
from helpers import (Move, get_valid_moves, execute_move, check_winner,
                     check_endgame, random_move, copy_state, top_view, LINES)
from constants import *
import numpy as np
import time
import random

DEPTH = 3
WIN_SCORE = 100000

class TimeUp(Exception):
    pass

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

        self.player = player
        self.opponent = opponent
        self.deadline = start + STEP_TIME_LIMIT - 0.05
        self.time_up = False

        # if move win then play it
        for mv in moves:
            b, r = copy_state(board, reserves)
            execute_move(b, r, player, mv)
            if check_winner(b, player) == player:
                return mv
        
        # alpha-beta search 
        random.shuffle(moves)
        best_move = moves[0]
        best_val = -float("inf")
        alpha, beta = -float("inf"), float("inf")

        for mv in moves:
            b, r = copy_state(board, reserves)
            execute_move(b, r, player, mv)

            t = self.terminal_score(b, player, DEPTH - 1)
            if t is not None:
                val = t
            else:
                val = self.alphabeta(b, r, DEPTH - 1, alpha, beta, False)

            if self.time_up:
                break  # this move's value is incomplete (alpha beta stopped) so we ignore it and stop

            if val > best_val:
                best_val, best_move = val, mv
            
            #the state were are at now is a max node
            alpha = max(alpha, best_val)

        return best_move
    
    #returns a winning score (or a losing score) if a player wins
    def terminal_score(self, board, mover, depth):
        other = self.opponent if mover == self.player else self.player

        if check_winner(board, other) == other:
            return (WIN_SCORE + depth) if other == self.player else -(WIN_SCORE + depth)
        
        if check_winner(board, mover) == mover:
            return (WIN_SCORE + depth) if mover == self.player else -(WIN_SCORE + depth)
        
        return None
    
    
    def alphabeta(self, board, reserves, depth, alpha, beta, maximizing):
        if time.perf_counter() > self.deadline:
            self.time_up = True
            return 0  # ignored 

        if depth <= 0:
            return self.evaluate(board, reserves)

        mover = self.player if maximizing else self.opponent
        child_moves = get_valid_moves(board, reserves, mover)
        if not child_moves:
            return self.evaluate(board, reserves)

        if maximizing:
            best = -float("inf")
            for mv in child_moves:
                b, r = copy_state(board, reserves)
                execute_move(b, r, mover, mv)

                t = self.terminal_score(b, mover, depth - 1)
                val = t if t is not None else self.alphabeta(b, r, depth - 1, alpha, beta, False)

                if self.time_up: #recursively return 0 when time is up
                    return 0
                
                best = max(best, val)
                alpha = max(alpha, best)
                if alpha >= beta:
                    break

            return best
        
        else:
            best = float("inf")
            for mv in child_moves:
                b, r = copy_state(board, reserves)
                execute_move(b, r, mover, mv)

                t = self.terminal_score(b, mover, depth - 1)
                val = t if t is not None else self.alphabeta(b, r, depth - 1, alpha, beta, True)

                if self.time_up:
                    return 0
                
                best = min(best, val)
                beta = min(beta, best)
                if alpha >= beta:
                    break
            return best
        

    def evaluate(self, board, reserves): # need to choose a heuristic
        top = top_view(board)
        n = len(top)
        L = WIN_LENGTH
        weights = [0, 1, 10, 100, 1000]
        score = 0

        for r in range(n):
            for c in range(n):
                for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    er, ec = r + dr * (L - 1), c + dc * (L - 1)
                    if not (0 <= er < n and 0 <= ec < n):
                        continue
                    mine = theirs = 0
                    dead = False
                    for i in range(L):
                        owner = top[r + dr * i][c + dc * i]
                        if owner == self.player:
                            mine += 1
                        elif owner == self.opponent:
                            theirs += 1
                        elif owner != 0:        # blocked marker, if it shows up as non-zero
                            dead = True
                            break
                    if dead:
                        continue
                    if theirs == 0 and mine > 0:
                        score += weights[min(mine, 4)]
                    elif mine == 0 and theirs > 0:
                        score -= 2 * weights[min(theirs, 4)]

        return score

            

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
