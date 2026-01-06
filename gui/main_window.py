"""
Main window GUI for the Internet Tracker application.
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from utils import format_bytes, format_speed
from gui.history_view import HistoryView
from gui.apps_view import AppsView


class MainWindow:
    """Main application window."""
    
    def __init__(self, root, monitor, data_store, process_monitor=None, on_close_callback=None):
        """
        Initialize the main window.
        
        Args:
            root (tk.Tk): Root tkinter window
            monitor (NetworkMonitor): Network monitor instance
            data_store (DataStore): Data store instance
            process_monitor (ProcessMonitor, optional): Process monitor instance
            on_close_callback (callable, optional): Called when window is closed
        """
        self.root = root
        self.monitor = monitor
        self.data_store = data_store
        self.process_monitor = process_monitor
        self.on_close_callback = on_close_callback
        
        self.setup_window()
        self.create_widgets()
        self.update_display()
    
    def setup_window(self):
        """Configure window properties."""
        self.root.title("Internet Tracker")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
    
    def create_widgets(self):
        """Create and layout GUI widgets with tabs."""
        # Create notebook (tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Overview Tab
        self.overview_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(self.overview_frame, text="Overview")
        self.create_overview_tab()
        
        # History Tab
        self.history_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.history_frame, text="History")
        self.history_view = HistoryView(self.history_frame, self.data_store)
        
        # Apps Tab
        if self.process_monitor:
            self.apps_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.apps_frame, text="Apps")
            self.apps_view = AppsView(self.apps_frame, self.process_monitor)
    
    def create_overview_tab(self):
        """Create the overview tab with current stats."""
        # Title
        title_label = ttk.Label(
            self.overview_frame,
            text="Internet Usage Tracker",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Current Speed Section
        speed_frame = ttk.LabelFrame(self.overview_frame, text="Current Speed", padding="15")
        speed_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Download speed
        ttk.Label(speed_frame, text="Download:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.download_speed_label = ttk.Label(speed_frame, text="0 B/s", font=("Arial", 12, "bold"))
        self.download_speed_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Upload speed
        ttk.Label(speed_frame, text="Upload:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.upload_speed_label = ttk.Label(speed_frame, text="0 B/s", font=("Arial", 12, "bold"))
        self.upload_speed_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Session Usage Section
        session_frame = ttk.LabelFrame(self.overview_frame, text="Session Usage", padding="15")
        session_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(session_frame, text="Downloaded:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.session_download_label = ttk.Label(session_frame, text="0 B", font=("Arial", 11))
        self.session_download_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(session_frame, text="Uploaded:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.session_upload_label = ttk.Label(session_frame, text="0 B", font=("Arial", 11))
        self.session_upload_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(session_frame, text="Total:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.session_total_label = ttk.Label(session_frame, text="0 B", font=("Arial", 11, "bold"))
        self.session_total_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Today's Usage Section
        today_frame = ttk.LabelFrame(self.overview_frame, text="Today's Usage", padding="15")
        today_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(today_frame, text="Downloaded:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.today_download_label = ttk.Label(today_frame, text="0 B", font=("Arial", 11))
        self.today_download_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(today_frame, text="Uploaded:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.today_upload_label = ttk.Label(today_frame, text="0 B", font=("Arial", 11))
        self.today_upload_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(today_frame, text="Total:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.today_total_label = ttk.Label(today_frame, text="0 B", font=("Arial", 11, "bold"))
        self.today_total_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # All Time Usage Section
        alltime_frame = ttk.LabelFrame(self.overview_frame, text="All Time Usage", padding="15")
        alltime_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(alltime_frame, text="Downloaded:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.alltime_download_label = ttk.Label(alltime_frame, text="0 B", font=("Arial", 11))
        self.alltime_download_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(alltime_frame, text="Uploaded:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.alltime_upload_label = ttk.Label(alltime_frame, text="0 B", font=("Arial", 11))
        self.alltime_upload_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(alltime_frame, text="Total:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.alltime_total_label = ttk.Label(alltime_frame, text="0 B", font=("Arial", 11, "bold"))
        self.alltime_total_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Session Info
        info_frame = ttk.Frame(self.overview_frame)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.session_info_label = ttk.Label(
            info_frame,
            text="Session started: --:--:--",
            font=("Arial", 9),
            foreground="gray"
        )
        self.session_info_label.pack()
        
        # Buttons
        button_frame = ttk.Frame(self.overview_frame)
        button_frame.pack(fill=tk.X)
        
        self.reset_button = ttk.Button(
            button_frame,
            text="Reset Session",
            command=self.reset_session
        )
        self.reset_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.minimize_button = ttk.Button(
            button_frame,
            text="Minimize to Tray",
            command=self.minimize_to_tray
        )
        self.minimize_button.pack(side=tk.LEFT)
    
    def update_display(self):
        """Update all display labels with current data (Overview tab only)."""
        # Get monitor stats
        stats = self.monitor.get_stats()
        session_sent = stats['total_sent']
        session_received = stats['total_received']
        
        # Update current speeds
        self.download_speed_label.config(text=format_speed(stats['download_speed']))
        self.upload_speed_label.config(text=format_speed(stats['upload_speed']))
        
        # Update session usage
        self.session_download_label.config(text=format_bytes(session_received))
        self.session_upload_label.config(text=format_bytes(session_sent))
        session_total = session_sent + session_received
        self.session_total_label.config(text=format_bytes(session_total))
        
        # Update today's usage
        today_sent, today_received = self.data_store.get_today_usage()
        self.today_download_label.config(text=format_bytes(today_received))
        self.today_upload_label.config(text=format_bytes(today_sent))
        today_total = today_sent + today_received
        self.today_total_label.config(text=format_bytes(today_total))
        
        # Update all-time usage
        alltime_sent, alltime_received = self.data_store.get_total_usage()
        self.alltime_download_label.config(text=format_bytes(alltime_received))
        self.alltime_upload_label.config(text=format_bytes(alltime_sent))
        alltime_total = alltime_sent + alltime_received
        self.alltime_total_label.config(text=format_bytes(alltime_total))
        
        # Update session info
        session_duration = datetime.now() - stats['session_start']
        hours, remainder = divmod(int(session_duration.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.session_info_label.config(
            text=f"Session started: {stats['session_start'].strftime('%H:%M:%S')} | Duration: {hours:02d}:{minutes:02d}:{seconds:02d}"
        )
        
        # Schedule next update
        self.root.after(1000, self.update_display)
    
    def reset_session(self):
        """Reset the current session counters."""
        self.monitor.reset_session()
        if self.process_monitor:
            self.process_monitor.reset_session()
    
    def minimize_to_tray(self):
        """Hide window (minimize to tray)."""
        self.root.withdraw()
    
    def show_window(self):
        """Show the window."""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def on_closing(self):
        """Handle window close event."""
        if self.on_close_callback:
            self.on_close_callback()
        else:
            self.root.withdraw()  # Hide instead of destroy
