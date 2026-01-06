"""
Database operations for storing and retrieving network usage data.
"""
import sqlite3
import os
from datetime import datetime, timedelta
from utils import get_database_path


class DataStore:
    """Manages SQLite database for network usage tracking."""
    
    def __init__(self, db_path=None):
        """
        Initialize the data store.
        
        Args:
            db_path (str, optional): Path to database file. If None, uses default.
        """
        self.db_path = db_path or get_database_path()
        self.init_database()
    
    def get_connection(self):
        """Get a database connection."""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create usage_history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                bytes_sent INTEGER NOT NULL,
                bytes_received INTEGER NOT NULL,
                interface TEXT
            )
        ''')
        
        # Create daily_totals table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_totals (
                date TEXT PRIMARY KEY,
                total_sent INTEGER NOT NULL DEFAULT 0,
                total_received INTEGER NOT NULL DEFAULT 0,
                last_updated DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_usage_record(self, bytes_sent, bytes_received, interface=None):
        """
        Add a usage record to the database.
        
        Args:
            bytes_sent (int): Bytes sent
            bytes_received (int): Bytes received
            interface (str, optional): Network interface name
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO usage_history (timestamp, bytes_sent, bytes_received, interface)
            VALUES (?, ?, ?, ?)
        ''', (datetime.now().isoformat(), bytes_sent, bytes_received, interface))
        
        # Update daily totals
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT total_sent, total_received FROM daily_totals WHERE date = ?
        ''', (today,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing record
            new_sent = existing[0] + bytes_sent
            new_received = existing[1] + bytes_received
            cursor.execute('''
                UPDATE daily_totals 
                SET total_sent = ?, total_received = ?, last_updated = ?
                WHERE date = ?
            ''', (new_sent, new_received, datetime.now().isoformat(), today))
        else:
            # Insert new record
            cursor.execute('''
                INSERT INTO daily_totals (date, total_sent, total_received, last_updated)
                VALUES (?, ?, ?, ?)
            ''', (today, bytes_sent, bytes_received, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def get_total_usage(self):
        """
        Get total usage across all time.
        
        Returns:
            tuple: (total_sent, total_received) in bytes
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT SUM(bytes_sent), SUM(bytes_received)
            FROM usage_history
        ''')
        
        result = cursor.fetchone()
        conn.close()
        
        total_sent = result[0] if result[0] else 0
        total_received = result[1] if result[1] else 0
        
        return (total_sent, total_received)
    
    def get_today_usage(self):
        """
        Get today's usage totals.
        
        Returns:
            tuple: (total_sent, total_received) in bytes
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT total_sent, total_received
            FROM daily_totals
            WHERE date = ?
        ''', (today,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return (result[0], result[1])
        return (0, 0)
    
    def get_session_usage(self, session_start_time):
        """
        Get usage since session started.
        
        Args:
            session_start_time (datetime): Session start time
            
        Returns:
            tuple: (total_sent, total_received) in bytes
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        start_iso = session_start_time.isoformat()
        cursor.execute('''
            SELECT SUM(bytes_sent), SUM(bytes_received)
            FROM usage_history
            WHERE timestamp >= ?
        ''', (start_iso,))
        
        result = cursor.fetchone()
        conn.close()
        
        total_sent = result[0] if result[0] else 0
        total_received = result[1] if result[1] else 0
        
        return (total_sent, total_received)
    
    def get_usage_by_time_period(self, minutes):
        """
        Get usage for the past N minutes.
        
        Args:
            minutes (int): Number of minutes to look back
            
        Returns:
            tuple: (total_sent, total_received) in bytes
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        start_time = datetime.now() - timedelta(minutes=minutes)
        start_iso = start_time.isoformat()
        
        cursor.execute('''
            SELECT SUM(bytes_sent), SUM(bytes_received)
            FROM usage_history
            WHERE timestamp >= ?
        ''', (start_iso,))
        
        result = cursor.fetchone()
        conn.close()
        
        total_sent = result[0] if result[0] else 0
        total_received = result[1] if result[1] else 0
        
        return (total_sent, total_received)
    
    def get_detailed_history(self, minutes):
        """
        Get detailed history records for the past N minutes.
        
        Args:
            minutes (int): Number of minutes to look back
            
        Returns:
            list: List of tuples (timestamp, bytes_sent, bytes_received, interface)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        start_time = datetime.now() - timedelta(minutes=minutes)
        start_iso = start_time.isoformat()
        
        cursor.execute('''
            SELECT timestamp, bytes_sent, bytes_received, interface
            FROM usage_history
            WHERE timestamp >= ?
            ORDER BY timestamp DESC
        ''', (start_iso,))
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def get_history_summary(self, minutes):
        """
        Get summary of usage for the past N minutes with additional details.
        
        Args:
            minutes (int): Number of minutes to look back
            
        Returns:
            dict: Dictionary with 'total_sent', 'total_received', 'total', 'record_count', 'first_record', 'last_record'
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        start_time = datetime.now() - timedelta(minutes=minutes)
        start_iso = start_time.isoformat()
        
        # Get totals and count
        cursor.execute('''
            SELECT SUM(bytes_sent), SUM(bytes_received), COUNT(*)
            FROM usage_history
            WHERE timestamp >= ?
        ''', (start_iso,))
        
        result = cursor.fetchone()
        total_sent = result[0] if result[0] else 0
        total_received = result[1] if result[1] else 0
        record_count = result[2] if result[2] else 0
        
        # Get first and last record timestamps
        cursor.execute('''
            SELECT MIN(timestamp), MAX(timestamp)
            FROM usage_history
            WHERE timestamp >= ?
        ''', (start_iso,))
        
        time_result = cursor.fetchone()
        first_record = time_result[0] if time_result[0] else None
        last_record = time_result[1] if time_result[1] else None
        
        conn.close()
        
        return {
            'total_sent': total_sent,
            'total_received': total_received,
            'total': total_sent + total_received,
            'record_count': record_count,
            'first_record': first_record,
            'last_record': last_record
        }
