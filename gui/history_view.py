"""
History log view component with time period filters and detailed/summary views.
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from utils import format_bytes


class HistoryView:
    """History log view with time period filters."""
    
    # Time periods in minutes
    TIME_PERIODS = {
        '30 mins': 30,
        '1 hour': 60,
        '4 hours': 240,
        '12 hours': 720,
        '24 hours': 1440
    }
    
    def __init__(self, parent, data_store):
        """
        Initialize the history view.
        
        Args:
            parent: Parent widget (frame)
            data_store (DataStore): Data store instance
        """
        self.parent = parent
        self.data_store = data_store
        self.current_period_minutes = 60  # Default: 1 hour
        self.view_mode = 'summary'  # 'summary' or 'detailed'
        
        self.create_widgets()
        self.update_display()
    
    def create_widgets(self):
        """Create and layout widgets."""
        # Time period filter buttons
        period_frame = ttk.LabelFrame(self.parent, text="Time Period", padding="10")
        period_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.period_buttons = {}
        for period_name, minutes in self.TIME_PERIODS.items():
            btn = ttk.Button(
                period_frame,
                text=period_name,
                command=lambda m=minutes, name=period_name: self.set_time_period(m, name)
            )
            btn.pack(side=tk.LEFT, padx=5)
            self.period_buttons[minutes] = btn
        
        # View mode toggle
        view_frame = ttk.Frame(self.parent, padding="10")
        view_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(view_frame, text="View Mode:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.summary_btn = ttk.Button(
            view_frame,
            text="Summary",
            command=lambda: self.set_view_mode('summary')
        )
        self.summary_btn.pack(side=tk.LEFT, padx=5)
        
        self.detailed_btn = ttk.Button(
            view_frame,
            text="Detailed Log",
            command=lambda: self.set_view_mode('detailed')
        )
        self.detailed_btn.pack(side=tk.LEFT, padx=5)
        
        # Content frame (will switch between summary and detailed)
        self.content_frame = ttk.Frame(self.parent)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Summary view widgets (initial)
        self.summary_frame = None
        self.detailed_frame = None
        
        self.create_summary_view()
    
    def create_summary_view(self):
        """Create summary view widgets."""
        if self.detailed_frame:
            self.detailed_frame.destroy()
        
        if self.summary_frame:
            self.summary_frame.destroy()
        
        self.summary_frame = ttk.LabelFrame(self.content_frame, text="Summary", padding="15")
        self.summary_frame.pack(fill=tk.BOTH, expand=True)
        
        # Summary labels
        ttk.Label(self.summary_frame, text="Total Downloaded:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.summary_download_label = ttk.Label(self.summary_frame, text="0 B", font=("Arial", 11))
        self.summary_download_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(self.summary_frame, text="Total Uploaded:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.summary_upload_label = ttk.Label(self.summary_frame, text="0 B", font=("Arial", 11))
        self.summary_upload_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(self.summary_frame, text="Total Usage:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.summary_total_label = ttk.Label(self.summary_frame, text="0 B", font=("Arial", 11, "bold"))
        self.summary_total_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(self.summary_frame, text="Record Count:", font=("Arial", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.summary_count_label = ttk.Label(self.summary_frame, text="0", font=("Arial", 11))
        self.summary_count_label.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Label(self.summary_frame, text="Time Range:", font=("Arial", 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.summary_range_label = ttk.Label(self.summary_frame, text="--", font=("Arial", 9), foreground="gray")
        self.summary_range_label.grid(row=4, column=1, sticky=tk.W, padx=(10, 0), pady=5)
    
    def create_detailed_view(self):
        """Create detailed log view widgets."""
        if self.summary_frame:
            self.summary_frame.destroy()
        
        if self.detailed_frame:
            self.detailed_frame.destroy()
        
        self.detailed_frame = ttk.LabelFrame(self.content_frame, text="Detailed Log", padding="10")
        self.detailed_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for detailed log
        columns = ('Timestamp', 'Downloaded', 'Uploaded', 'Total', 'Interface')
        self.detailed_tree = ttk.Treeview(self.detailed_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.detailed_tree.heading('Timestamp', text='Timestamp')
        self.detailed_tree.heading('Downloaded', text='Downloaded')
        self.detailed_tree.heading('Uploaded', text='Uploaded')
        self.detailed_tree.heading('Total', text='Total')
        self.detailed_tree.heading('Interface', text='Interface')
        
        self.detailed_tree.column('Timestamp', width=150)
        self.detailed_tree.column('Downloaded', width=100)
        self.detailed_tree.column('Uploaded', width=100)
        self.detailed_tree.column('Total', width=100)
        self.detailed_tree.column('Interface', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.detailed_frame, orient=tk.VERTICAL, command=self.detailed_tree.yview)
        self.detailed_tree.configure(yscrollcommand=scrollbar.set)
        
        self.detailed_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def set_time_period(self, minutes, period_name):
        """Set the time period filter."""
        self.current_period_minutes = minutes
        self.update_display()
    
    def set_view_mode(self, mode):
        """Set the view mode (summary or detailed)."""
        self.view_mode = mode
        if mode == 'summary':
            self.create_summary_view()
        else:
            self.create_detailed_view()
        self.update_display()
    
    def update_display(self):
        """Update the display with current data."""
        if self.view_mode == 'summary':
            self.update_summary_view()
        else:
            self.update_detailed_view()
        
        # Schedule next update
        self.parent.after(5000, self.update_display)  # Update every 5 seconds
    
    def update_summary_view(self):
        """Update summary view with current data."""
        if not self.summary_frame:
            return
        
        summary = self.data_store.get_history_summary(self.current_period_minutes)
        
        self.summary_download_label.config(text=format_bytes(summary['total_received']))
        self.summary_upload_label.config(text=format_bytes(summary['total_sent']))
        self.summary_total_label.config(text=format_bytes(summary['total']))
        self.summary_count_label.config(text=str(summary['record_count']))
        
        # Time range
        if summary['first_record'] and summary['last_record']:
            try:
                first = datetime.fromisoformat(summary['first_record'])
                last = datetime.fromisoformat(summary['last_record'])
                range_text = f"{first.strftime('%H:%M:%S')} - {last.strftime('%H:%M:%S')}"
            except:
                range_text = f"Last {self.current_period_minutes} minutes"
        else:
            range_text = f"Last {self.current_period_minutes} minutes"
        
        self.summary_range_label.config(text=range_text)
    
    def update_detailed_view(self):
        """Update detailed log view with current data."""
        if not self.detailed_tree:
            return
        
        # Clear existing items
        for item in self.detailed_tree.get_children():
            self.detailed_tree.delete(item)
        
        # Get detailed history
        records = self.data_store.get_detailed_history(self.current_period_minutes)
        
        # Add records to treeview (limit to 1000 most recent)
        for record in records[:1000]:
            timestamp_str, bytes_sent, bytes_received, interface = record
            try:
                timestamp = datetime.fromisoformat(timestamp_str)
                timestamp_display = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp_display = timestamp_str
            
            total = bytes_sent + bytes_received
            interface_display = interface if interface else 'N/A'
            
            self.detailed_tree.insert('', 'end', values=(
                timestamp_display,
                format_bytes(bytes_received),
                format_bytes(bytes_sent),
                format_bytes(total),
                interface_display
            ))

