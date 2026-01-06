"""
System tray icon implementation for the Internet Tracker.
"""
import pystray
from PIL import Image, ImageDraw
import threading


class TrayIcon:
    """System tray icon with context menu."""
    
    def __init__(self, show_window_callback, exit_callback, get_stats_callback=None):
        """
        Initialize the system tray icon.
        
        Args:
            show_window_callback (callable): Function to show the main window
            exit_callback (callable): Function to exit the application
            get_stats_callback (callable, optional): Function to get current stats for tooltip
        """
        self.show_window_callback = show_window_callback
        self.exit_callback = exit_callback
        self.get_stats_callback = get_stats_callback
        self.icon = None
        self.icon_thread = None
        self.running = False
    
    def create_icon_image(self):
        """
        Create a simple icon image.
        
        Returns:
            PIL.Image: Icon image
        """
        # Create a 64x64 image with transparent background
        image = Image.new('RGB', (64, 64), color=(70, 130, 180))  # Steel blue background
        draw = ImageDraw.Draw(image)
        
        # Draw a simple network/graph icon
        # Draw some bars representing data usage
        bar_width = 8
        bar_spacing = 4
        x_start = 12
        y_base = 50
        
        # Draw bars of different heights
        bars = [20, 35, 25, 45, 30, 40]
        for i, height in enumerate(bars):
            x = x_start + i * (bar_width + bar_spacing)
            y_top = y_base - height
            draw.rectangle([x, y_top, x + bar_width, y_base], fill=(255, 255, 255))
        
        # Draw a small upward arrow on top
        arrow_points = [(32, 15), (25, 25), (32, 20), (39, 25)]
        draw.polygon(arrow_points, fill=(255, 255, 255))
        
        return image
    
    def create_menu(self):
        """Create the context menu for the tray icon."""
        menu = pystray.Menu(
            pystray.MenuItem("Show Window", self.on_show_window),
            pystray.MenuItem("Exit", self.on_exit)
        )
        return menu
    
    def on_show_window(self, icon, item):
        """Handle show window menu item click."""
        self.show_window_callback()
    
    def on_exit(self, icon, item):
        """Handle exit menu item click."""
        self.running = False
        self.icon.stop()
        self.exit_callback()
    
    def update_tooltip(self):
        """Update the tooltip with current stats."""
        if self.get_stats_callback and self.icon:
            try:
                stats = self.get_stats_callback()
                if stats:
                    from utils import format_bytes
                    total = stats.get('total_sent', 0) + stats.get('total_received', 0)
                    tooltip = f"Internet Tracker\nTotal: {format_bytes(total)}"
                    self.icon.title = tooltip
            except:
                pass
    
    def start(self):
        """Start the tray icon in a background thread."""
        if self.running:
            return
        
        self.running = True
        image = self.create_icon_image()
        menu = self.create_menu()
        
        self.icon = pystray.Icon("InternetTracker", image, "Internet Tracker", menu)
        
        # Start icon in a separate thread
        self.icon_thread = threading.Thread(target=self._run_icon, daemon=True)
        self.icon_thread.start()
        
        # Start tooltip update thread
        tooltip_thread = threading.Thread(target=self._update_tooltip_loop, daemon=True)
        tooltip_thread.start()
    
    def _run_icon(self):
        """Run the icon (called in thread)."""
        self.icon.run()
    
    def _update_tooltip_loop(self):
        """Update tooltip periodically (called in thread)."""
        import time
        while self.running:
            time.sleep(5)  # Update every 5 seconds
            if self.running:
                self.update_tooltip()
    
    def stop(self):
        """Stop the tray icon."""
        self.running = False
        if self.icon:
            self.icon.stop()


