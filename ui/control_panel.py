"""
Control Panel Component
Contains all user controls for configuring and running the Knight's Tour.
"""

import tkinter as tk
from tkinter import ttk
from config import (
    COLORS, FONTS, BOARD_SIZES, ALGORITHMS, ALGORITHM_INFO,
    DEFAULT_ANIMATION_SPEED, MIN_ANIMATION_SPEED, MAX_ANIMATION_SPEED,
    DEFAULT_ALGORITHM
)


class ScrollableFrame(tk.Frame):
    """A scrollable frame container."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        # Create canvas and scrollbar
        self.canvas = tk.Canvas(self, bg=COLORS['panel'], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS['panel'])
        
        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Pack widgets
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # Update canvas width when frame resizes
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)


class ControlPanel:
    """
    Control panel with settings and action buttons.
    
    Provides controls for:
    - Algorithm selection
    - Board size selection
    - Starting position
    - Animation speed
    - Start/Pause/Stop/Reset actions
    """
    
    def __init__(self, parent: tk.Frame, callbacks: dict):
        """
        Initialize the control panel.
        
        Args:
            parent: Parent tkinter frame
            callbacks: Dictionary of callback functions
        """
        self.parent = parent
        self.callbacks = callbacks
        self.n = 8  # Current board size
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Create all UI components."""
        # Outer container
        self.outer_frame = tk.Frame(self.parent, bg=COLORS['panel'])
        self.outer_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        # Scrollable container
        self.scroll_container = ScrollableFrame(self.outer_frame, bg=COLORS['panel'])
        self.scroll_container.pack(fill=tk.BOTH, expand=True)
        
        # Content goes in the scrollable frame
        self.frame = self.scroll_container.scrollable_frame
        self.frame.configure(padx=20, pady=20)
        
        self._create_algorithm_section()
        self._create_separator()
        self._create_settings_section()
        self._create_separator()
        self._create_controls_section()
        self._create_separator()
        self._create_legend_section()
        
    def _create_algorithm_section(self):
        """Create the algorithm selection section."""
        # Section header
        tk.Label(
            self.frame, 
            text="🧠 Algorithm",
            font=FONTS['heading'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w', pady=(0, 10))
        
        # Algorithm dropdown
        algo_frame = tk.Frame(self.frame, bg=COLORS['panel'])
        algo_frame.pack(fill=tk.X, pady=5)
        
        self.algo_var = tk.StringVar(value=DEFAULT_ALGORITHM)
        algo_combo = ttk.Combobox(
            algo_frame, 
            textvariable=self.algo_var,
            values=ALGORITHMS,
            state='readonly', 
            width=18
        )
        algo_combo.pack(fill=tk.X)
        algo_combo.bind('<<ComboboxSelected>>', self._on_algo_change)
        
        # Algorithm info label
        self.algo_info = tk.Label(
            self.frame, 
            text=ALGORITHM_INFO[DEFAULT_ALGORITHM],
            font=FONTS['tiny'],
            fg=COLORS['info'], 
            bg=COLORS['panel'],
            justify=tk.LEFT,
            wraplength=180
        )
        self.algo_info.pack(anchor='w', pady=(5, 0))
        
    def _create_settings_section(self):
        """Create the settings section."""
        # Section header
        tk.Label(
            self.frame, 
            text="⚙️ Settings",
            font=FONTS['heading'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w', pady=(0, 10))
        
        # Board Size
        self._create_board_size_control()
        
        # Starting Position
        self._create_position_control()
        
        # Animation Speed
        self._create_speed_control()
        
    def _create_board_size_control(self):
        """Create board size dropdown."""
        size_frame = tk.Frame(self.frame, bg=COLORS['panel'])
        size_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            size_frame, 
            text="Board Size:", 
            font=FONTS['normal'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w')
        
        self.size_var = tk.StringVar(value="8x8")
        size_combo = ttk.Combobox(
            size_frame, 
            textvariable=self.size_var,
            values=[f"{s}x{s}" for s in BOARD_SIZES],
            state='readonly', 
            width=15
        )
        size_combo.pack(fill=tk.X, pady=5)
        size_combo.bind('<<ComboboxSelected>>', self._on_size_change)
        
        # Warning label for BFS
        self.size_warning = tk.Label(
            size_frame,
            text="",
            font=FONTS['tiny'],
            fg=COLORS['warning'],
            bg=COLORS['panel']
        )
        self.size_warning.pack(anchor='w')
        
    def _create_position_control(self):
        """Create starting position spinboxes."""
        pos_frame = tk.Frame(self.frame, bg=COLORS['panel'])
        pos_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            pos_frame, 
            text="Starting Position:", 
            font=FONTS['normal'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w')
        
        pos_inner = tk.Frame(pos_frame, bg=COLORS['panel'])
        pos_inner.pack(fill=tk.X, pady=5)
        
        tk.Label(
            pos_inner, 
            text="Row:", 
            font=FONTS['small'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT)
        
        self.start_row = tk.Spinbox(pos_inner, from_=0, to=7, width=5)
        self.start_row.pack(side=tk.LEFT, padx=5)
        
        tk.Label(
            pos_inner, 
            text="Col:", 
            font=FONTS['small'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(side=tk.LEFT, padx=(10, 0))
        
        self.start_col = tk.Spinbox(pos_inner, from_=0, to=7, width=5)
        self.start_col.pack(side=tk.LEFT, padx=5)
        
    def _create_speed_control(self):
        """Create animation speed slider."""
        speed_frame = tk.Frame(self.frame, bg=COLORS['panel'])
        speed_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            speed_frame, 
            text="Animation Speed:", 
            font=FONTS['normal'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w')
        
        self.speed_var = tk.IntVar(value=DEFAULT_ANIMATION_SPEED)
        speed_scale = tk.Scale(
            speed_frame, 
            from_=MIN_ANIMATION_SPEED, 
            to=MAX_ANIMATION_SPEED, 
            orient=tk.HORIZONTAL,
            variable=self.speed_var, 
            bg=COLORS['panel'],
            fg=COLORS['text'], 
            highlightthickness=0,
            troughcolor=COLORS['bg'], 
            length=180
        )
        speed_scale.pack(fill=tk.X, pady=5)
        speed_scale.bind('<Motion>', self._update_speed_label)
        speed_scale.bind('<ButtonRelease-1>', self._update_speed_label)
        
        self.speed_label = tk.Label(
            speed_frame, 
            text=f"{DEFAULT_ANIMATION_SPEED}ms (Fast)",
            font=FONTS['small'],
            fg=COLORS['accent'], 
            bg=COLORS['panel']
        )
        self.speed_label.pack()
        
    def _create_controls_section(self):
        """Create the controls section with action buttons."""
        tk.Label(
            self.frame, 
            text="🎮 Controls",
            font=FONTS['heading'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w', pady=(0, 15))
        
        btn_style = {
            'font': FONTS['button'], 
            'width': 18, 
            'height': 2,
            'borderwidth': 0, 
            'cursor': 'hand2'
        }
        
        self.start_btn = tk.Button(
            self.frame, 
            text="▶️ Start Tour",
            bg=COLORS['btn_start'], 
            fg='white',
            command=self.callbacks.get('on_start'),
            **btn_style
        )
        self.start_btn.pack(pady=5)
        
        self.pause_btn = tk.Button(
            self.frame, 
            text="⏸️ Pause",
            bg=COLORS['btn_pause'], 
            fg='#1a1a1a',
            command=self.callbacks.get('on_pause'),
            state=tk.DISABLED,
            **btn_style
        )
        self.pause_btn.pack(pady=5)
        
        self.reset_btn = tk.Button(
            self.frame, 
            text="🔄 Reset",
            bg=COLORS['btn_reset'], 
            fg='white',
            command=self.callbacks.get('on_reset'),
            **btn_style
        )
        self.reset_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(
            self.frame, 
            text="⏹️ Stop",
            bg=COLORS['btn_stop'], 
            fg='white',
            command=self.callbacks.get('on_stop'),
            state=tk.DISABLED,
            **btn_style
        )
        self.stop_btn.pack(pady=5)
        
    def _create_legend_section(self):
        """Create the legend section."""
        tk.Label(
            self.frame, 
            text="📋 Legend",
            font=FONTS['heading'],
            fg=COLORS['text'], 
            bg=COLORS['panel']
        ).pack(anchor='w', pady=(0, 10))
        
        legends = [
            (COLORS['visited'], "Visited Square"),
            (COLORS['backtrack'], "Cleared (Backtrack)"),
            (COLORS['backtrack_from'], "Return Position"),
            (COLORS['path'], "Knight's Path"),
        ]
        
        for color, text in legends:
            leg_frame = tk.Frame(self.frame, bg=COLORS['panel'])
            leg_frame.pack(fill=tk.X, pady=2)
            
            color_box = tk.Canvas(
                leg_frame, 
                width=20, 
                height=20,
                bg=color, 
                highlightthickness=1,
                highlightbackground='white'
            )
            color_box.pack(side=tk.LEFT, padx=(0, 10))
            
            tk.Label(
                leg_frame, 
                text=text, 
                font=FONTS['small'],
                fg=COLORS['text'], 
                bg=COLORS['panel']
            ).pack(side=tk.LEFT)
            
    def _create_separator(self):
        """Add a horizontal separator."""
        ttk.Separator(self.frame, orient='horizontal').pack(fill=tk.X, pady=15)
        
    def _on_algo_change(self, event=None):
        """Handle algorithm change."""
        algo = self.algo_var.get()
        self.algo_info.config(text=ALGORITHM_INFO.get(algo, ""))
        self._update_warnings()
        
    def _on_size_change(self, event=None):
        """Handle board size change."""
        size_str = self.size_var.get()
        self.n = int(size_str.split('x')[0])
        
        # Update spinbox ranges
        self.start_row.config(to=self.n - 1)
        self.start_col.config(to=self.n - 1)
        
        self._update_warnings()
        
        if self.callbacks.get('on_size_change'):
            self.callbacks['on_size_change'](self.n)
            
    def _update_warnings(self):
        """Update warning labels based on current settings."""
        algo = self.algo_var.get()
        
        if algo == "BFS" and self.n > 6:
            self.size_warning.config(text="⚠️ BFS may run out of memory!")
        elif algo == "DFS (Plain)" and self.n > 6:
            self.size_warning.config(text="⚠️ Plain DFS may be very slow!")
        else:
            self.size_warning.config(text="")
            
    def _update_speed_label(self, event=None):
        """Update speed label text."""
        speed = self.speed_var.get()
        if speed <= 5:
            desc = "⚡ INSTANT"
        elif speed <= 15:
            desc = "🚀 Ultra Fast"
        elif speed < 50:
            desc = "Very Fast"
        elif speed < 100:
            desc = "Fast"
        elif speed < 200:
            desc = "Normal"
        elif speed < 400:
            desc = "Slow"
        else:
            desc = "Very Slow"
        self.speed_label.config(text=f"{speed}ms ({desc})")
        
    def get_algorithm(self) -> str:
        """Get the selected algorithm name."""
        return self.algo_var.get()
        
    def get_start_position(self) -> tuple:
        """Get the selected starting position."""
        try:
            row = int(self.start_row.get())
            col = int(self.start_col.get())
            row = max(0, min(row, self.n - 1))
            col = max(0, min(col, self.n - 1))
            return row, col
        except ValueError:
            return 0, 0
            
    def get_animation_speed(self) -> int:
        """Get the current animation speed in milliseconds."""
        return self.speed_var.get()
        
    def set_solving_state(self, solving: bool):
        """Update button states based on solving state."""
        if solving:
            self.start_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.NORMAL)
            self.reset_btn.config(state=tk.DISABLED)
        else:
            self.start_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED, text="⏸️ Pause")
            self.stop_btn.config(state=tk.DISABLED)
            self.reset_btn.config(state=tk.NORMAL)
            
    def set_paused_state(self, paused: bool):
        """Update pause button text."""
        if paused:
            self.pause_btn.config(text="▶️ Resume")
        else:
            self.pause_btn.config(text="⏸️ Pause")
