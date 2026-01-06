"""
Network monitoring module using psutil to track data usage.
"""
import psutil
import threading
import time
from datetime import datetime


class NetworkMonitor:
    """Monitors network usage in a background thread."""
    
    def __init__(self, callback=None, interval=1.0):
        """
        Initialize the network monitor.
        
        Args:
            callback (callable, optional): Function to call with usage data
                Signature: callback(bytes_sent, bytes_received, upload_speed, download_speed)
            interval (float): Update interval in seconds (default: 1.0)
        """
        self.callback = callback
        self.interval = interval
        self.running = False
        self.monitor_thread = None
        
        # Previous counters for calculating delta
        self.prev_counters = {}
        self.prev_time = None
        
        # Current totals
        self.total_sent = 0
        self.total_received = 0
        self.current_upload_speed = 0
        self.current_download_speed = 0
        
        # Session start time
        self.session_start = datetime.now()
    
    def get_active_interfaces(self):
        """
        Get list of active network interfaces.
        
        Returns:
            list: List of interface names that are up and have addresses
        """
        interfaces = []
        net_io = psutil.net_io_counters(pernic=True)
        
        net_if_addrs = psutil.net_if_addrs()
        
        for interface_name in net_io.keys():
            # Check if interface has addresses (is active)
            if interface_name in net_if_addrs and len(net_if_addrs[interface_name]) > 0:
                # Check if interface is up
                try:
                    net_if_stats = psutil.net_if_stats()
                    if interface_name in net_if_stats:
                        if net_if_stats[interface_name].isup:
                            interfaces.append(interface_name)
                except:
                    interfaces.append(interface_name)
        
        return interfaces
    
    def start(self):
        """Start monitoring in a background thread."""
        if self.running:
            return
        
        self.running = True
        self.session_start = datetime.now()
        self.prev_counters = {}
        self.prev_time = time.time()
        self.total_sent = 0
        self.total_received = 0
        
        # Initialize counters for all interfaces
        net_io = psutil.net_io_counters(pernic=True)
        for interface_name in self.get_active_interfaces():
            if interface_name in net_io:
                self.prev_counters[interface_name] = net_io[interface_name]
        
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop(self):
        """Stop monitoring."""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)
    
    def _monitor_loop(self):
        """Main monitoring loop (runs in background thread)."""
        while self.running:
            try:
                current_time = time.time()
                net_io = psutil.net_io_counters(pernic=True)
                
                total_sent = 0
                total_received = 0
                
                # Calculate delta for each active interface
                for interface_name in self.get_active_interfaces():
                    if interface_name not in net_io:
                        continue
                    
                    current_counter = net_io[interface_name]
                    
                    if interface_name in self.prev_counters:
                        prev_counter = self.prev_counters[interface_name]
                        
                        # Calculate delta
                        sent_delta = current_counter.bytes_sent - prev_counter.bytes_sent
                        recv_delta = current_counter.bytes_recv - prev_counter.bytes_recv
                        
                        # Handle counter reset (if bytes decreased)
                        if sent_delta < 0:
                            sent_delta = current_counter.bytes_sent
                        if recv_delta < 0:
                            recv_delta = current_counter.bytes_recv
                        
                        total_sent += sent_delta
                        total_received += recv_delta
                    
                    # Update previous counter
                    self.prev_counters[interface_name] = current_counter
                
                # Update totals
                self.total_sent += total_sent
                self.total_received += total_received
                
                # Calculate speeds (bytes per second)
                time_delta = current_time - self.prev_time if self.prev_time else self.interval
                if time_delta > 0:
                    self.current_upload_speed = total_sent / time_delta
                    self.current_download_speed = total_received / time_delta
                
                self.prev_time = current_time
                
                # Call callback if provided
                if self.callback:
                    self.callback(
                        self.total_sent,
                        self.total_received,
                        self.current_upload_speed,
                        self.current_download_speed
                    )
                
                time.sleep(self.interval)
                
            except Exception as e:
                # Log error but continue monitoring
                print(f"Error in monitor loop: {e}")
                time.sleep(self.interval)
    
    def get_stats(self):
        """
        Get current statistics.
        
        Returns:
            dict: Dictionary with stats (total_sent, total_received, upload_speed, download_speed)
        """
        return {
            'total_sent': self.total_sent,
            'total_received': self.total_received,
            'upload_speed': self.current_upload_speed,
            'download_speed': self.current_download_speed,
            'session_start': self.session_start
        }
    
    def reset_session(self):
        """Reset session counters."""
        self.total_sent = 0
        self.total_received = 0
        self.session_start = datetime.now()


