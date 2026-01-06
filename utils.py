"""
Utility functions for the Internet Tracker application.
"""
import os
import sys


def format_bytes(bytes_value):
    """
    Convert bytes to human-readable format.
    
    Args:
        bytes_value (int): Number of bytes
        
    Returns:
        str: Formatted string (B, KB, MB, GB, TB)
    """
    if bytes_value == 0:
        return "0 B"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} PB"


def format_speed(bytes_per_second):
    """
    Convert bytes per second to human-readable speed format.
    
    Args:
        bytes_per_second (float): Bytes per second
        
    Returns:
        str: Formatted string (B/s, KB/s, MB/s, GB/s)
    """
    return format_bytes(bytes_per_second) + "/s"


def get_app_directory():
    """
    Get the directory where the application is running from.
    Works both in development and when packaged as .exe.
    
    Returns:
        str: Application directory path
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return os.path.dirname(sys.executable)
    else:
        # Running as script
        return os.path.dirname(os.path.abspath(__file__))


def get_database_path():
    """
    Get the full path to the database file.
    
    Returns:
        str: Full path to usage.db
    """
    return os.path.join(get_app_directory(), "usage.db")


def get_config_path():
    """
    Get the full path to the config file.
    
    Returns:
        str: Full path to config.json
    """
    return os.path.join(get_app_directory(), "config.json")


