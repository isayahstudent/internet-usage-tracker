"""
Per-process network monitoring module.
"""
import psutil
import threading
import time
from datetime import datetime


class ProcessMonitor:
    """Monitors network usage per process."""
    
    def __init__(self, callback=None, interval=3.0):
        """
        Initialize the process monitor.
        
        Args:
            callback (callable, optional): Function to call with process data
                Signature: callback(process_dict)
            interval (float): Update interval in seconds (default: 3.0)
        """
        self.callback = callback
        self.interval = interval
        self.running = False
        self.monitor_thread = None
        
        # Process data: {pid: {'name': str, 'sent': int, 'received': int, 'prev_sent': int, 'prev_received': int}}
        self.process_data = {}
        self.process_data_lock = threading.Lock()
        
        # Session start time
        self.session_start = datetime.now()
    
    def start(self):
        """Start monitoring in a background thread."""
        if self.running:
            return
        
        self.running = True
        self.session_start = datetime.now()
        self.process_data = {}
        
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
                self._update_process_data()
                time.sleep(self.interval)
            except Exception as e:
                print(f"Error in process monitor loop: {e}")
                time.sleep(self.interval)
    
    def _update_process_data(self):
        """Update process network usage data."""
        try:
            # Get all network connections
            connections = psutil.net_connections(kind='inet')
            
            # Group connections by PID
            pid_connections = {}
            for conn in connections:
                if conn.status == 'ESTABLISHED' and conn.pid is not None:
                    pid = conn.pid
                    if pid not in pid_connections:
                        pid_connections[pid] = []
                    pid_connections[pid].append(conn)
            
            # Get I/O counters for processes with connections
            current_processes = {}
            for pid in pid_connections.keys():
                try:
                    proc = psutil.Process(pid)
                    io_counters = proc.io_counters()
                    name = proc.name()
                    
                    current_processes[pid] = {
                        'name': name,
                        'io_read': io_counters.read_bytes,
                        'io_write': io_counters.write_bytes,
                        'connection_count': len(pid_connections[pid])
                    }
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Update process data
            with self.process_data_lock:
                # Remove processes that are no longer active
                active_pids = set(current_processes.keys())
                existing_pids = set(self.process_data.keys())
                for pid in existing_pids - active_pids:
                    del self.process_data[pid]
                
                # Update or add processes
                for pid, proc_info in current_processes.items():
                    if pid in self.process_data:
                        # Calculate delta
                        prev_data = self.process_data[pid]
                        prev_read = prev_data.get('prev_io_read', proc_info['io_read'])
                        prev_write = prev_data.get('prev_io_write', proc_info['io_write'])
                        
                        read_delta = proc_info['io_read'] - prev_read
                        write_delta = proc_info['io_write'] - prev_write
                        
                        # Handle counter reset
                        if read_delta < 0:
                            read_delta = proc_info['io_read']
                        if write_delta < 0:
                            write_delta = proc_info['io_write']
                        
                        # Update totals (estimating network I/O as a portion of total I/O)
                        # Since we can't distinguish network I/O from disk I/O on Windows,
                        # we'll use a simple heuristic: if process has network connections,
                        # attribute some I/O to network (this is an approximation)
                        network_ratio = min(0.3, 0.1 * proc_info['connection_count'])  # Heuristic
                        
                        self.process_data[pid]['received'] += int(read_delta * network_ratio)
                        self.process_data[pid]['sent'] += int(write_delta * network_ratio)
                        self.process_data[pid]['prev_io_read'] = proc_info['io_read']
                        self.process_data[pid]['prev_io_write'] = proc_info['io_write']
                        self.process_data[pid]['connection_count'] = proc_info['connection_count']
                    else:
                        # New process
                        self.process_data[pid] = {
                            'name': proc_info['name'],
                            'pid': pid,
                            'sent': 0,
                            'received': 0,
                            'prev_io_read': proc_info['io_read'],
                            'prev_io_write': proc_info['io_write'],
                            'connection_count': proc_info['connection_count']
                        }
                
                # Call callback if provided
                if self.callback:
                    self.callback(self.get_process_list())
        
        except Exception as e:
            print(f"Error updating process data: {e}")
    
    def get_process_data(self):
        """
        Get process data dictionary (for direct access).
        
        Returns:
            dict: Dictionary of {pid: process_data}
        """
        with self.process_data_lock:
            # Return a copy of the process data
            import copy
            return copy.deepcopy(self.process_data)
    
    def get_process_list(self):
        """
        Get list of processes with network usage.
        
        Returns:
            list: List of dictionaries with process info
        """
        with self.process_data_lock:
            processes = []
            for pid, data in self.process_data.items():
                total = data['sent'] + data['received']
                if total > 0:  # Only include processes with some usage
                    processes.append({
                        'pid': pid,
                        'name': data['name'],
                        'sent': data['sent'],
                        'received': data['received'],
                        'total': total,
                        'connections': data.get('connection_count', 0)
                    })
            
            # Sort by total usage (descending)
            processes.sort(key=lambda x: x['total'], reverse=True)
            return processes
    
    def reset_session(self):
        """Reset session counters."""
        with self.process_data_lock:
            for pid in self.process_data:
                self.process_data[pid]['sent'] = 0
                self.process_data[pid]['received'] = 0
        self.session_start = datetime.now()

