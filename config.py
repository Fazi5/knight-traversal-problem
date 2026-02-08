"""
Configuration Module
Contains constants and settings for the Knight's Tour application.
"""

# Available board sizes
BOARD_SIZES = [5, 6, 7, 8, 10, 12]

# Available algorithms
ALGORITHMS = [
    "DFS + Warnsdorff",
    "DFS (Plain)", 
    "BFS"
]

# Algorithm descriptions for tooltips
ALGORITHM_INFO = {
    "DFS + Warnsdorff": "Depth-First Search with Warnsdorff's heuristic.\nVery fast - prioritizes squares with fewer exits.",
    "DFS (Plain)": "Plain Depth-First Search without optimization.\nSlower - explores moves in fixed order.",
    "BFS": "Breadth-First Search.\n⚠️ Memory intensive - only for 5x5 or 6x6 boards!"
}

# Default settings
DEFAULT_BOARD_SIZE = 8
DEFAULT_ANIMATION_SPEED = 50  # milliseconds
DEFAULT_START_POSITION = (0, 0)
DEFAULT_ALGORITHM = "DFS + Warnsdorff"

# Animation speed bounds
MIN_ANIMATION_SPEED = 1    # Ultra fast
MAX_ANIMATION_SPEED = 500

# Cell size mapping based on board size
CELL_SIZE_MAP = {
    5: 80,
    6: 70,
    7: 65,
    8: 60,
    10: 50,
    12: 40
}

# Color scheme
COLORS = {
    # Chess board colors
    'light_square': '#F0D9B5',
    'dark_square': '#B58863',
    
    # State colors
    'visited': '#81C784',
    'backtrack': '#EF5350',        # Red - square being cleared
    'backtrack_from': '#FFEB3B',   # Yellow - position knight returns to
    'exploring': '#64B5F6',        # Blue for BFS exploration
    'path': '#4CAF50',
    
    # UI colors
    'bg': '#1a1a2e',
    'panel': '#16213e',
    'text': '#e0e0e0',
    'accent': '#4CAF50',
    'warning': '#FFC107',
    'knight': '#1a1a2e',
    'info': '#2196F3',
    
    # Button colors
    'btn_start': '#4CAF50',
    'btn_pause': '#FFC107',
    'btn_reset': '#2196F3',
    'btn_stop': '#EF5350',
}

# Font settings
FONTS = {
    'title': ('Segoe UI', 24, 'bold'),
    'heading': ('Segoe UI', 14, 'bold'),
    'normal': ('Segoe UI', 11),
    'small': ('Segoe UI', 10),
    'tiny': ('Segoe UI', 9),
    'button': ('Segoe UI', 11, 'bold'),
    'board_number': ('Segoe UI', 12, 'bold'),
    'knight_symbol': ('Segoe UI', 18),
    'stats': ('Segoe UI', 12),
    'stats_value': ('Segoe UI', 12, 'bold'),
}
