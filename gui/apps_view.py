"""
Per-application network usage view component.
"""
import tkinter as tk
from tkinter import ttk
from utils import format_bytes, format_speed


class AppsView:
    """Per-application network usage view with real-time updates."""
    
    def __init__(self, parent, process_monitor):
        """
        Initialize the apps view.
        
        Args:
            parent: Parent widget (frame)
            process_monitor (ProcessMonitor): Process monitor instance
        """
        self.parent = parent
        self.process_monitor = process_monitor
        
        self.create_widgets()
        self.update_display()
    
    def create_widgets(self):
        """Create and layout widgets."""
        # Title frame
        title_frame = ttk.Frame(self.parent, padding="10")
        title_frame.pack(fill=tk.X)
        
        ttk.Label(
            title_frame,
            text="Applications Using Network",
            font=("Arial", 12, "bold")
        ).pack(side=tk.LEFT)
        
        # Info label
        info_label = ttk.Label(
            title_frame,
            text="(Session totals - resets with session)",
            font=("Arial", 9),
            foreground="gray"
        )
        info_label.pack(side=tk.RIGHT)
        
        # Container frame for treeview and scrollbars (uses pack)
        tree_container = ttk.Frame(self.parent)
        tree_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Treeview for apps list
        columns = ('App Name', 'PID', 'Upload Speed', 'Download Speed', 'Total Sent', 'Total Received', 'Total')
        self.apps_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=20)
        
        # Configure columns
        self.apps_tree.heading('App Name', text='App Name')
        self.apps_tree.heading('PID', text='PID')
        self.apps_tree.heading('Upload Speed', text='Upload Speed')
        self.apps_tree.heading('Download Speed', text='Download Speed')
        self.apps_tree.heading('Total Sent', text='Total Sent')
        self.apps_tree.heading('Total Received', text='Total Received')
        self.apps_tree.heading('Total', text='Total')
        
        self.apps_tree.column('App Name', width=200, anchor=tk.W)
        self.apps_tree.column('PID', width=80, anchor=tk.CENTER)
        self.apps_tree.column('Upload Speed', width=120, anchor=tk.E)
        self.apps_tree.column('Download Speed', width=120, anchor=tk.E)
        self.apps_tree.column('Total Sent', width=120, anchor=tk.E)
        self.apps_tree.column('Total Received', width=120, anchor=tk.E)
        self.apps_tree.column('Total', width=120, anchor=tk.E)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.apps_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient=tk.HORIZONTAL, command=self.apps_tree.xview)
        self.apps_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout inside tree_container (this is OK - different parent)
        self.apps_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        # Configure grid weights for tree_container
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # Sortable columns
        for col in columns:
            self.apps_tree.heading(col, command=lambda c=col: self.sort_column(c))
        
        self.last_process_data = {}
    
    def sort_column(self, col):
        """Sort treeview by column."""
        items = [(self.apps_tree.set(item, col), item) for item in self.apps_tree.get_children('')]
        
        # Try to sort as numbers if possible
        try:
            items.sort(key=lambda t: float(t[0].split()[0]) if t[0] else 0, reverse=True)
        except:
            items.sort(key=lambda t: t[0], reverse=False)
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.apps_tree.move(item, '', index)
    
    def update_display(self):
        """Update the apps list display."""
        # Clear existing items
        for item in self.apps_tree.get_children():
            self.apps_tree.delete(item)
        
        # Get current process data
        try:
            process_data = self.process_monitor.get_process_data()
        except:
            process_data = {}
        
        # Add processes to treeview
        apps_list = []
        for pid, data in process_data.items():
            name = data.get('name', 'Unknown')
            sent = data.get('sent', 0)
            received = data.get('received', 0)
            total = sent + received
            
            # Calculate speeds (simple estimation - would need timestamp tracking for accurate speeds)
            # For now, just show session totals
            upload_speed = 0  # Would need to track speeds per process
            download_speed = 0
            
            apps_list.append({
                'name': name,
                'pid': pid,
                'sent': sent,
                'received': received,
                'total': total,
                'upload_speed': upload_speed,
                'download_speed': download_speed
            })
        
        # Sort by total usage (descending)
        apps_list.sort(key=lambda x: x['total'], reverse=True)
        
        # Insert into treeview
        for app in apps_list:
            self.apps_tree.insert('', 'end', values=(
                app['name'],
                app['pid'],
                format_speed(app['upload_speed']),
                format_speed(app['download_speed']),
                format_bytes(app['sent']),
                format_bytes(app['received']),
                format_bytes(app['total'])
            ))
        
        # Schedule next update
        self.parent.after(2000, self.update_display)  # Update every 2 seconds

