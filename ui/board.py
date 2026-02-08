"""
Chess Board Component
Handles the visual representation of the chess board and knight movement.
"""

import tkinter as tk
from config import COLORS, FONTS, CELL_SIZE_MAP


class ChessBoard:
    """
    Canvas-based chess board visualization component.
    
    Handles drawing the board, visited squares, knight path, and knight position.
    """
    
    def __init__(self, parent: tk.Frame, board_size: int = 8):
        """
        Initialize the chess board.
        
        Args:
            parent: Parent tkinter frame
            board_size: Size of the board (n x n)
        """
        self.parent = parent
        self.n = board_size
        self.cell_size = CELL_SIZE_MAP.get(board_size, 60)
        
        # Board state
        self.board_state = [[-1 for _ in range(self.n)] for _ in range(self.n)]
        self.path = []
        self.current_pos = None
        self.previous_pos = None  # Track where knight came from
        self.backtrack_pos = None  # The square being cleared (red)
        self.is_backtracking = False
        self.is_exploring = False  # For BFS blue color
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Create the UI components."""
        # Container frame
        self.frame = tk.Frame(self.parent, bg=COLORS['panel'], padx=20, pady=20)
        self.frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Status label
        self.status_label = tk.Label(
            self.frame, 
            text="Ready to start!",
            font=FONTS['heading'],
            fg=COLORS['accent'], 
            bg=COLORS['panel']
        )
        self.status_label.pack(pady=(0, 15))
        
        # Canvas for chess board
        canvas_size = self.n * self.cell_size
        self.canvas = tk.Canvas(
            self.frame, 
            width=canvas_size, 
            height=canvas_size,
            bg=COLORS['bg'], 
            highlightthickness=2,
            highlightbackground=COLORS['accent']
        )
        self.canvas.pack()
        
        self.draw_empty()
        
    def resize(self, new_size: int):
        """Resize the board for a different n x n size."""
        self.n = new_size
        self.cell_size = CELL_SIZE_MAP.get(new_size, 60)
        self.reset()
        
    def reset(self):
        """Reset the board to empty state."""
        self.board_state = [[-1 for _ in range(self.n)] for _ in range(self.n)]
        self.path = []
        self.current_pos = None
        self.previous_pos = None
        self.backtrack_pos = None
        self.is_backtracking = False
        self.is_exploring = False
        self.set_status("Ready to start!", COLORS['accent'])
        self.draw_empty()
        
    def set_status(self, text: str, color: str = None):
        """Update the status label."""
        self.status_label.config(text=text)
        if color:
            self.status_label.config(fg=color)
            
    def draw_empty(self):
        """Draw an empty chess board."""
        self.canvas.delete("all")
        canvas_size = self.n * self.cell_size
        self.canvas.config(width=canvas_size, height=canvas_size)
        
        for i in range(self.n):
            for j in range(self.n):
                x1, y1 = j * self.cell_size, i * self.cell_size
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size
                
                color = COLORS['light_square'] if (i + j) % 2 == 0 else COLORS['dark_square']
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='#333')
                
    def draw(self):
        """Draw the current board state with path and knight."""
        self.canvas.delete("all")
        
        # Draw squares
        for i in range(self.n):
            for j in range(self.n):
                self._draw_square(i, j)
        
        # Draw path
        self._draw_path()
        
        # Draw knight
        if self.current_pos:
            self._draw_knight(*self.current_pos)
            
    def _draw_square(self, i: int, j: int):
        """Draw a single square at position (i, j)."""
        x1, y1 = j * self.cell_size, i * self.cell_size
        x2, y2 = x1 + self.cell_size, y1 + self.cell_size
        
        # Determine base square color
        base_color = COLORS['light_square'] if (i + j) % 2 == 0 else COLORS['dark_square']
        
        # Visited squares are green
        if self.board_state[i][j] >= 0:
            color = COLORS['visited']
        else:
            color = base_color
        
        # Special highlighting during backtracking
        if self.is_backtracking:
            # Red for the square being cleared
            if self.backtrack_pos == (i, j):
                color = COLORS['backtrack']
            # Yellow for where knight returns to
            elif self.current_pos == (i, j):
                color = COLORS['backtrack_from']
        # Normal current position highlighting
        elif self.current_pos == (i, j):
            if self.is_exploring:
                color = COLORS['exploring']  # Blue for BFS
            
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='#333')
        
        # Draw move number on visited squares (not on backtracked square)
        if self.board_state[i][j] >= 0 and not (self.is_backtracking and self.backtrack_pos == (i, j)):
            cx, cy = x1 + self.cell_size // 2, y1 + self.cell_size // 2
            self.canvas.create_text(
                cx, cy, 
                text=str(self.board_state[i][j]),
                font=FONTS['board_number'],
                fill='#1a1a1a'
            )
            
    def _draw_path(self):
        """Draw the knight's path as a line."""
        if len(self.path) > 1:
            points = []
            for (px, py) in self.path:
                cx = py * self.cell_size + self.cell_size // 2
                cy = px * self.cell_size + self.cell_size // 2
                points.extend([cx, cy])
            if len(points) >= 4:
                self.canvas.create_line(
                    points, 
                    fill=COLORS['path'], 
                    width=3, 
                    smooth=True
                )
                
    def _draw_knight(self, i: int, j: int):
        """Draw the knight at position (i, j)."""
        cx = j * self.cell_size + self.cell_size // 2
        cy = i * self.cell_size + self.cell_size // 2
        radius = self.cell_size // 3
        
        # Choose knight color based on state
        if self.is_backtracking:
            knight_color = COLORS['backtrack_from']  # Yellow when backtracking
        elif self.is_exploring:
            knight_color = COLORS['exploring']  # Blue for BFS
        else:
            knight_color = COLORS['knight']
        
        self.canvas.create_oval(
            cx - radius, cy - radius, 
            cx + radius, cy + radius,
            fill=knight_color, 
            outline='white', 
            width=2
        )
        self.canvas.create_text(
            cx, cy, 
            text="♞", 
            font=FONTS['knight_symbol'], 
            fill='white'
        )
        
    def update_position(self, x: int, y: int, move_num: int, is_backtrack: bool, is_exploring: bool = False):
        """
        Update the board with a new move.
        
        Args:
            x, y: Position of the move
            move_num: Move number (-1 for backtrack)
            is_backtrack: Whether this is a backtracking move (DFS)
            is_exploring: Whether this is an exploration move (BFS)
        """
        self.is_backtracking = is_backtrack
        self.is_exploring = is_exploring
        
        if is_backtrack:
            # Store the square being cleared (will show red)
            self.backtrack_pos = (x, y)
            # Knight moves back to the previous position in path
            if len(self.path) >= 2:
                self.current_pos = self.path[-2]  # Go to second-to-last
            elif len(self.path) == 1:
                self.current_pos = self.path[0]  # Stay at start
            else:
                self.current_pos = (x, y)
            
            # Clear the backtracked square
            self.board_state[x][y] = -1
            
            # Remove from path
            if self.path and self.path[-1] == (x, y):
                self.path.pop()
        else:
            # Forward move
            self.backtrack_pos = None
            self.previous_pos = self.current_pos
            self.current_pos = (x, y)
            self.board_state[x][y] = move_num
            
            # For BFS, don't append to path (it rebuilds state each time)
            if not is_exploring:
                self.path.append((x, y))
