"""
Main entry point for the Internet Tracker application.
"""
import tkinter as tk
import sys
import time
from datetime import datetime
from network_monitor import NetworkMonitor
from process_monitor import ProcessMonitor
from data_store import DataStore
from gui.main_window import MainWindow
from gui.tray_icon import TrayIcon


class InternetTrackerApp:
    """Main application class."""
    
    def __init__(self):
        """Initialize the application."""
        self.root = None
        self.main_window = None
        self.monitor = None
        self.process_monitor = None
        self.data_store = None
        self.tray_icon = None
        self.running = True
        
        # Initialize data store
        self.data_store = DataStore()
        
        # Initialize network monitor with callback
        self.monitor = NetworkMonitor(
            callback=self.on_usage_update,
            interval=1.0
        )
        
        # Initialize process monitor
        self.process_monitor = ProcessMonitor(interval=3.0)
        
        # Initialize GUI
        self.setup_gui()
        
        # Initialize system tray
        self.setup_tray()
    
    def setup_gui(self):
        """Setup the main window GUI."""
        self.root = tk.Tk()
        self.main_window = MainWindow(
            self.root,
            self.monitor,
            self.data_store,
            process_monitor=self.process_monitor,
            on_close_callback=self.on_window_close
        )
    
    def setup_tray(self):
        """Setup the system tray icon."""
        self.tray_icon = TrayIcon(
            show_window_callback=self.show_window,
            exit_callback=self.exit_app,
            get_stats_callback=self.monitor.get_stats
        )
        self.tray_icon.start()
    
    def on_usage_update(self, bytes_sent, bytes_received, upload_speed, download_speed):
        """
        Callback for network monitor updates.
        
        Args:
            bytes_sent (int): Total bytes sent in session
            bytes_received (int): Total bytes received in session
            upload_speed (float): Current upload speed (bytes/s)
            download_speed (float): Current download speed (bytes/s)
        """
        # Store usage data periodically (every 10 seconds)
        # This reduces database writes
        current_time = datetime.now()
        if not hasattr(self, 'last_save_time'):
            self.last_save_time = current_time
        
        time_delta = (current_time - self.last_save_time).total_seconds()
        if time_delta >= 10:  # Save every 10 seconds
            try:
                # Calculate delta since last save
                if not hasattr(self, 'last_saved_sent'):
                    self.last_saved_sent = 0
                    self.last_saved_received = 0
                
                sent_delta = bytes_sent - self.last_saved_sent
                received_delta = bytes_received - self.last_saved_received
                
                if sent_delta > 0 or received_delta > 0:
                    self.data_store.add_usage_record(sent_delta, received_delta)
                
                self.last_saved_sent = bytes_sent
                self.last_saved_received = bytes_received
                self.last_save_time = current_time
            except Exception as e:
                print(f"Error saving usage data: {e}")
    
    def show_window(self):
        """Show the main window."""
        if self.main_window:
            self.main_window.show_window()
    
    def on_window_close(self):
        """Handle window close event."""
        if self.main_window:
            self.main_window.minimize_to_tray()
    
    def exit_app(self):
        """Exit the application."""
        self.running = False
        
        # Stop monitors
        if self.monitor:
            self.monitor.stop()
        if self.process_monitor:
            self.process_monitor.stop()
        
        # Stop tray icon
        if self.tray_icon:
            self.tray_icon.stop()
        
        # Destroy window
        if self.root:
            self.root.quit()
            self.root.destroy()
        
        sys.exit(0)
    
    def run(self):
        """Run the application."""
        # Start monitoring
        self.monitor.start()
        if self.process_monitor:
            self.process_monitor.start()
        
        # Show window initially
        self.show_window()
        
        # Run tkinter main loop
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.exit_app()


def main():
    """Main entry point."""
    try:
        app = InternetTrackerApp()
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

