"""
Knight's Tour Visualizer - Main Application
An interactive visualization of the Knight's Tour problem with multiple algorithms.
"""

import tkinter as tk
import threading
import time

from config import COLORS, FONTS
from knight_tour import Algorithm, create_solver
from ui import ChessBoard, ControlPanel, StatsPanel


class KnightsTourApp:
    """
    Main application class that orchestrates all components.
    """
    
    def __init__(self):
        """Initialize the application."""
        self.root = tk.Tk()
        self.root.title("🐴 Knight's Tour Visualizer")
        self.root.configure(bg=COLORS['bg'])
        self.root.resizable(True, True)
        
        # State
        self.solver = None
        self.solving = False
        self.start_time = 0
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Set up the main UI layout."""
        # Main container
        main_frame = tk.Frame(self.root, bg=COLORS['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="♞ Knight's Tour Visualizer",
            font=FONTS['title'],
            fg=COLORS['accent'], 
            bg=COLORS['bg']
        )
        title_label.pack(pady=(0, 20))
        
        # Content frame (controls + board)
        content_frame = tk.Frame(main_frame, bg=COLORS['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Control Panel
        callbacks = {
            'on_start': self._start_tour,
            'on_pause': self._toggle_pause,
            'on_stop': self._stop_tour,
            'on_reset': self._reset,
            'on_size_change': self._on_size_change
        }
        self.control_panel = ControlPanel(content_frame, callbacks)
        
        # Chess Board
        self.board = ChessBoard(content_frame, board_size=8)
        
        # Stats Panel
        self.stats_panel = StatsPanel(main_frame)
        
    def _get_algorithm_enum(self, algo_name: str) -> Algorithm:
        """Convert algorithm name string to enum."""
        algo_map = {
            "DFS + Warnsdorff": Algorithm.DFS_WARNSDORFF,
            "DFS (Plain)": Algorithm.DFS_PLAIN,
            "BFS": Algorithm.BFS,
        }
        return algo_map.get(algo_name, Algorithm.DFS_WARNSDORFF)
        
    def _on_size_change(self, new_size: int):
        """Handle board size change."""
        self.board.resize(new_size)
        self.stats_panel.reset()
        
    def _start_tour(self):
        """Start solving the Knight's Tour."""
        if self.solving:
            return
            
        self._reset()
        self.solving = True
        
        # Update UI state
        self.control_panel.set_solving_state(True)
        
        # Get settings
        start_x, start_y = self.control_panel.get_start_position()
        board_size = self.control_panel.n
        algo_name = self.control_panel.get_algorithm()
        algo_enum = self._get_algorithm_enum(algo_name)
        
        # Update stats panel with algorithm name
        self.stats_panel.update_algorithm(algo_name)
        
        self.board.set_status(f"Solving with {algo_name}...", COLORS['accent'])
        
        # Start solver thread
        def solve_thread():
            self.start_time = time.time()
            self._update_timer()
            
            # Create the appropriate solver
            self.solver = create_solver(algo_enum, board_size)
            success, elapsed = self.solver.solve(start_x, start_y, self._on_move)
            
            self.solving = False
            
            # Update UI on completion
            def on_complete():
                self.control_panel.set_solving_state(False)
                
                if success:
                    self.board.set_status("✅ Tour Complete!", COLORS['accent'])
                elif self.solver.stopped:
                    self.board.set_status("⏹️ Tour Stopped", COLORS['warning'])
                else:
                    self.board.set_status("❌ No Solution Found", COLORS['backtrack'])
                    
                # Final stats update
                if self.solver:
                    self.stats_panel.update_nodes(self.solver.nodes_explored)
                    
            self.root.after(0, on_complete)
            
        thread = threading.Thread(target=solve_thread, daemon=True)
        thread.start()
        
    def _on_move(self, x: int, y: int, move_num: int, is_backtrack: bool, is_exploring: bool = False):
        """Callback for each move during solving."""
        self.board.update_position(x, y, move_num, is_backtrack, is_exploring)
        
        # Update status with appropriate color
        if is_backtrack:
            status = f"🔙 Backtracking from ({x}, {y})"
            color = COLORS['backtrack']
        elif is_exploring:
            total = self.control_panel.n ** 2
            status = f"🔍 Exploring ({x}, {y}) - Move {move_num + 1}/{total}"
            color = COLORS.get('exploring', COLORS['info'])
        else:
            total = self.control_panel.n ** 2
            status = f"Move {move_num + 1}/{total} → ({x}, {y})"
            color = COLORS['accent']
        
        # Thread-safe UI update
        def update_ui():
            self.board.set_status(status, color)
            self.board.draw()
            
            # Update stats
            moves = len([s for row in self.board.board_state for s in row if s >= 0])
            self.stats_panel.update_moves(moves)
            
            if self.solver:
                self.stats_panel.update_backtracks(self.solver.backtracks)
                self.stats_panel.update_nodes(self.solver.nodes_explored)
                
        self.root.after(0, update_ui)
        
        # Animation delay
        speed = self.control_panel.get_animation_speed()
        time.sleep(speed / 1000)
        
    def _update_timer(self):
        """Update the elapsed time display."""
        if self.solving:
            elapsed = time.time() - self.start_time
            self.stats_panel.update_time(elapsed)
            self.root.after(100, self._update_timer)
            
    def _toggle_pause(self):
        """Toggle pause state."""
        if self.solver:
            self.solver.paused = not self.solver.paused
            self.control_panel.set_paused_state(self.solver.paused)
            
            if self.solver.paused:
                self.board.set_status("⏸️ Paused", COLORS['warning'])
                
    def _stop_tour(self):
        """Stop the current solving."""
        if self.solver:
            self.solver.stopped = True
            self.solver.paused = False
            
    def _reset(self):
        """Reset everything to initial state."""
        if self.solving and self.solver:
            self.solver.stopped = True
            self.solver.paused = False
            time.sleep(0.1)
            
        self.solving = False
        self.board.reset()
        self.stats_panel.reset()
        self.control_panel.set_solving_state(False)
        
    def run(self):
        """Start the application."""
        # Center window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'+{x}+{y}')
        
        self.root.mainloop()


# ---------------- ENTRY POINT ----------------
if __name__ == "__main__":
    app = KnightsTourApp()
    app.run()
