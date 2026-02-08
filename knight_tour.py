"""
Knight's Tour Algorithm Module
Contains multiple algorithms for solving the Knight's Tour problem.
"""

import time
from collections import deque
from enum import Enum
from abc import ABC, abstractmethod

# All possible knight moves (L-shaped)
MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (-2, -1), (-1, -2), (1, -2), (2, -1)
]


class Algorithm(Enum):
    """Available solving algorithms."""
    DFS_WARNSDORFF = "DFS + Warnsdorff"
    DFS_PLAIN = "DFS (Plain)"
    BFS = "BFS"


class KnightsTourBase(ABC):
    """Base class for Knight's Tour solvers."""
    
    def __init__(self, n: int):
        self.n = n
        self.board = [[-1 for _ in range(n)] for _ in range(n)]
        self.backtracks = 0
        self.move_history = []
        self.nodes_explored = 0
        
        # Control flags
        self.solving = False
        self.paused = False
        self.stopped = False
        
    def is_valid(self, x: int, y: int) -> bool:
        """Check if position is within board bounds."""
        return 0 <= x < self.n and 0 <= y < self.n
        
    def is_safe(self, x: int, y: int) -> bool:
        """Check if position is valid and unvisited."""
        return self.is_valid(x, y) and self.board[x][y] == -1

    def get_valid_moves(self, x: int, y: int) -> list:
        """Get all valid moves from position (x, y)."""
        moves = []
        for dx, dy in MOVES:
            nx, ny = x + dx, y + dy
            if self.is_safe(nx, ny):
                moves.append((nx, ny))
        return moves
        
    def reset(self):
        """Reset the board to initial state."""
        self.board = [[-1 for _ in range(self.n)] for _ in range(self.n)]
        self.backtracks = 0
        self.move_history = []
        self.nodes_explored = 0
        self.paused = False
        self.stopped = False
        
    def wait_if_paused(self):
        """Block while paused."""
        while self.paused and not self.stopped:
            time.sleep(0.1)
            
    @abstractmethod
    def solve(self, start_x: int, start_y: int, callback=None) -> tuple:
        """Solve the Knight's Tour. Returns (success, elapsed_time)."""
        pass


class DFSWarnsdorff(KnightsTourBase):
    """
    DFS solver with Warnsdorff's heuristic.
    Prioritizes moves to squares with fewer onward options.
    Most efficient for finding a solution quickly.
    """
    
    def get_degree(self, x: int, y: int) -> int:
        """Count available moves from position (x, y)."""
        return len(self.get_valid_moves(x, y))

    def get_sorted_moves(self, x: int, y: int) -> list:
        """Get moves sorted by Warnsdorff's rule (least degree first)."""
        moves = []
        for nx, ny in self.get_valid_moves(x, y):
            degree = self.get_degree(nx, ny)
            moves.append((degree, nx, ny))
        moves.sort()
        return [(nx, ny) for _, nx, ny in moves]

    def _solve_recursive(self, x: int, y: int, move_count: int, callback=None) -> bool:
        if self.stopped:
            return False
            
        self.wait_if_paused()
        self.nodes_explored += 1
            
        if move_count == self.n * self.n:
            return True

        for nx, ny in self.get_sorted_moves(x, y):
            if self.stopped:
                return False
                
            self.board[nx][ny] = move_count
            self.move_history.append((nx, ny, move_count, False))
            
            if callback:
                callback(nx, ny, move_count, False)
            
            if self._solve_recursive(nx, ny, move_count + 1, callback):
                return True

            self.board[nx][ny] = -1
            self.move_history.append((nx, ny, -1, True))
            self.backtracks += 1
            
            if callback:
                callback(nx, ny, -1, True)

        return False

    def solve(self, start_x: int = 0, start_y: int = 0, callback=None) -> tuple:
        self.solving = True
        self.stopped = False
        
        self.board[start_x][start_y] = 0
        self.move_history.append((start_x, start_y, 0, False))
        
        if callback:
            callback(start_x, start_y, 0, False)
        
        start_time = time.time()
        success = self._solve_recursive(start_x, start_y, 1, callback)
        end_time = time.time()
        
        self.solving = False
        return success, end_time - start_time


class DFSPlain(KnightsTourBase):
    """
    Plain DFS solver without heuristics.
    Explores moves in fixed order. Much slower than Warnsdorff.
    """

    def _solve_recursive(self, x: int, y: int, move_count: int, callback=None) -> bool:
        if self.stopped:
            return False
            
        self.wait_if_paused()
        self.nodes_explored += 1
            
        if move_count == self.n * self.n:
            return True

        # Plain order - no sorting
        for nx, ny in self.get_valid_moves(x, y):
            if self.stopped:
                return False
                
            self.board[nx][ny] = move_count
            self.move_history.append((nx, ny, move_count, False))
            
            if callback:
                callback(nx, ny, move_count, False)
            
            if self._solve_recursive(nx, ny, move_count + 1, callback):
                return True

            self.board[nx][ny] = -1
            self.move_history.append((nx, ny, -1, True))
            self.backtracks += 1
            
            if callback:
                callback(nx, ny, -1, True)

        return False

    def solve(self, start_x: int = 0, start_y: int = 0, callback=None) -> tuple:
        self.solving = True
        self.stopped = False
        
        self.board[start_x][start_y] = 0
        self.move_history.append((start_x, start_y, 0, False))
        
        if callback:
            callback(start_x, start_y, 0, False)
        
        start_time = time.time()
        success = self._solve_recursive(start_x, start_y, 1, callback)
        end_time = time.time()
        
        self.solving = False
        return success, end_time - start_time


class BFSSolver(KnightsTourBase):
    """
    BFS solver using level-order exploration.
    Memory intensive - only practical for small boards (5x5 or 6x6).
    Explores all possibilities at each depth before going deeper.
    """
    
    # Maximum states to keep in queue before giving up (memory protection)
    MAX_QUEUE_SIZE = 100000

    def solve(self, start_x: int = 0, start_y: int = 0, callback=None) -> tuple:
        self.solving = True
        self.stopped = False
        self.states_in_queue = 0
        
        start_time = time.time()
        
        # State: (x, y, move_count, board_state, path)
        initial_board = [[-1 for _ in range(self.n)] for _ in range(self.n)]
        initial_board[start_x][start_y] = 0
        
        queue = deque([(start_x, start_y, 1, initial_board, [(start_x, start_y)])])
        self.states_in_queue = 1
        
        if callback:
            callback(start_x, start_y, 0, False, False)  # (x, y, move, backtrack, exploring)
        
        success = False
        final_path = None
        prev_x, prev_y = start_x, start_y
        
        while queue and not self.stopped:
            self.wait_if_paused()
            
            if self.stopped:
                break
            
            # Check memory limit
            if len(queue) > self.MAX_QUEUE_SIZE:
                # Signal memory exceeded
                if callback:
                    self.board = [[-1 for _ in range(self.n)] for _ in range(self.n)]
                    callback(0, 0, -1, True, False)  # Show as error
                break
                
            x, y, move_count, board_state, path = queue.popleft()
            self.nodes_explored += 1
            
            # Show "exploring" state - this is BFS branching, not backtracking
            # When we move to a different branch, show blue "exploring" color
            is_exploring = (x != prev_x or y != prev_y) and len(path) <= len(self.move_history) if self.move_history else False
            
            # Visualize current exploration
            if callback:
                self.board = [row[:] for row in board_state]
                # 4th param: is_backtrack, 5th param: is_exploring (for BFS blue color)
                callback(x, y, move_count - 1, False, True)  # BFS always shows as "exploring"
            
            prev_x, prev_y = x, y
            self.move_history = [(px, py, i, False) for i, (px, py) in enumerate(path)]
            
            # Check if complete
            if move_count == self.n * self.n:
                self.board = board_state
                final_path = path
                success = True
                break
            
            # Explore all valid moves
            branches_added = 0
            for dx, dy in MOVES:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.n and 0 <= ny < self.n and board_state[nx][ny] == -1:
                    new_board = [row[:] for row in board_state]
                    new_board[nx][ny] = move_count
                    new_path = path + [(nx, ny)]
                    queue.append((nx, ny, move_count + 1, new_board, new_path))
                    branches_added += 1
            
            # Track queue size for stats
            self.states_in_queue = len(queue)
        
        end_time = time.time()
        
        # Record final path for history
        if success and final_path:
            self.move_history = [(px, py, i, False) for i, (px, py) in enumerate(final_path)]
        
        self.solving = False
        return success, end_time - start_time


def create_solver(algorithm: Algorithm, board_size: int) -> KnightsTourBase:
    """Factory function to create the appropriate solver."""
    solvers = {
        Algorithm.DFS_WARNSDORFF: DFSWarnsdorff,
        Algorithm.DFS_PLAIN: DFSPlain,
        Algorithm.BFS: BFSSolver,
    }
    return solvers[algorithm](board_size)


# Backward compatibility
class KnightsTour(DFSWarnsdorff):
    """Alias for DFSWarnsdorff for backward compatibility."""
    pass
