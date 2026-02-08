"""
Stats Panel Component
Displays real-time statistics during the Knight's Tour solving.
"""

import tkinter as tk
from config import COLORS, FONTS


class StatsPanel:
    """
    Panel displaying real-time statistics.
    
    Shows:
    - Algorithm being used
    - Number of moves made
    - Number of backtracks
    - Nodes explored
    - Elapsed time
    """
    
    def __init__(self, parent: tk.Frame):
        """
        Initialize the stats panel.
        
        Args:
            parent: Parent tkinter frame
        """
        self.parent = parent
        self._setup_ui()
        
    def _setup_ui(self):
        """Create the UI components."""
        self.frame = tk.Frame(self.parent, bg=COLORS['panel'], padx=20, pady=15)
        self.frame.pack(fill=tk.X, pady=(20, 0))
        
        stats_inner = tk.Frame(self.frame, bg=COLORS['panel'])
        stats_inner.pack()
        
        # Algorithm label
        tk.Label(
            stats_inner, 
            text="Algorithm:", 
            fg=COLORS['text'],
            font=FONTS['stats'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT, padx=5)
        
        self.algo_label = tk.Label(
            stats_inner, 
            text="-", 
            fg=COLORS['info'],
            font=FONTS['stats_value'], 
            bg=COLORS['panel']
        )
        self.algo_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Moves counter
        tk.Label(
            stats_inner, 
            text="Moves:", 
            fg=COLORS['text'],
            font=FONTS['stats'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT, padx=5)
        
        self.moves_label = tk.Label(
            stats_inner, 
            text="0", 
            fg=COLORS['accent'],
            font=FONTS['stats_value'], 
            bg=COLORS['panel']
        )
        self.moves_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Backtracks counter
        tk.Label(
            stats_inner, 
            text="Backtracks:", 
            fg=COLORS['text'],
            font=FONTS['stats'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT, padx=5)
        
        self.backtracks_label = tk.Label(
            stats_inner, 
            text="0", 
            fg=COLORS['backtrack'],
            font=FONTS['stats_value'], 
            bg=COLORS['panel']
        )
        self.backtracks_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Nodes explored counter
        tk.Label(
            stats_inner, 
            text="Nodes:", 
            fg=COLORS['text'],
            font=FONTS['stats'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT, padx=5)
        
        self.nodes_label = tk.Label(
            stats_inner, 
            text="0", 
            fg=COLORS['warning'],
            font=FONTS['stats_value'], 
            bg=COLORS['panel']
        )
        self.nodes_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Timer
        tk.Label(
            stats_inner, 
            text="Time:", 
            fg=COLORS['text'],
            font=FONTS['stats'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT, padx=5)
        
        self.time_label = tk.Label(
            stats_inner, 
            text="0.00s", 
            fg=COLORS['warning'],
            font=FONTS['stats_value'], 
            bg=COLORS['panel']
        )
        self.time_label.pack(side=tk.LEFT)
        
    def update_algorithm(self, name: str):
        """Update the algorithm label."""
        self.algo_label.config(text=name)
        
    def update_moves(self, count: int):
        """Update the moves counter."""
        self.moves_label.config(text=str(count))
        
    def update_backtracks(self, count: int):
        """Update the backtracks counter."""
        self.backtracks_label.config(text=str(count))
        
    def update_nodes(self, count: int):
        """Update the nodes explored counter."""
        self.nodes_label.config(text=str(count))
        
    def update_time(self, seconds: float):
        """Update the elapsed time."""
        self.time_label.config(text=f"{seconds:.2f}s")
        
    def reset(self):
        """Reset all stats to zero."""
        self.algo_label.config(text="-")
        self.moves_label.config(text="0")
        self.backtracks_label.config(text="0")
        self.nodes_label.config(text="0")
        self.time_label.config(text="0.00s")
