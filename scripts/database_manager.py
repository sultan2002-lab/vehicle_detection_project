"""
DATABASE HELPER CLASS
MySQL Connection and Operations for Vehicle Detection Project
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime
import pytz

class DatabaseManager:
    """
    MySQL Database Manager for Traffic Detection
    Handles all database operations
    """
    
    def __init__(self, host='localhost', user='mohdsultan', password='', database='traffic_detection'):
        """
        Initialize database connection
        
        Args:
            host: MySQL server host (default: localhost)
            user: MySQL username (default: mohdsultan)
            password: MySQL password (lucknow)
            database: Database name (default: traffic_detection)
        """
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """
        Establish database connection
        Returns: True if successful, False otherwise
        """
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            
            if self.connection.is_connected():
                self.cursor = self.connection.cursor()
                db_info = self.connection.get_server_info()
                print(f"✅ MySQL Connected! Server version: {db_info}")
                print(f"✅ Database: {self.database}")
                return True
                
        except Error as e:
            print(f"❌ Database Connection Error: {e}")
            return False
    
    def disconnect(self):
        """
        Close database connection safely
        """
        if self.connection and self.connection.is_connected():
            if self.cursor:
                self.cursor.close()
            self.connection.close()
            print("✅ MySQL Connection Closed")    
    
    def start_session(self, video_name, fps, duration):
        """
        Start new detection session with Indian timezone
        
        Args:
            video_name: Name of the video file
            fps: Frames per second
            duration: Video duration in seconds
            
        Returns:
            Session ID if successful, None otherwise
        """
        try:
            # Get current Indian time
            ist = pytz.timezone('Asia/Kolkata')
            current_time = datetime.now(ist)
            
            query = """
                INSERT INTO detection_sessions 
                (video_name, start_time, fps, video_duration, status)
                VALUES (%s, %s, %s, %s, 'running')
            """
            values = (video_name, current_time, fps, duration)
            
            cursor = self.connection.cursor()
            cursor.execute(query, values)
            self.connection.commit()
            
            session_id = cursor.lastrowid
            cursor.close()
            print(f"✅ Session Started! Session ID: {session_id}")
            return session_id
            
        except Error as e:
            print(f"❌ Error starting session: {e}")
            return None
    
    def update_session(self, session_id, total_frames, vehicle_counts, status='completed'):
        """
        Update session with final counts
        
        Args:
            session_id: Session ID to update
            total_frames: Total frames processed
            vehicle_counts: Dictionary with vehicle counts
            status: Session status (default: 'completed')
        """
        try:
            # Get current Indian time for end_time
            ist = pytz.timezone('Asia/Kolkata')
            end_time = datetime.now(ist)
            
            query = """
                UPDATE detection_sessions 
                SET 
                    end_time = %s,
                    total_frames = %s,
                    total_unique_vehicles = %s,
                    total_cars = %s,
                    total_bikes = %s,
                    total_buses = %s,
                    total_trucks = %s,
                    status = %s
                WHERE session_id = %s
            """
            
            values = (
                end_time,
                total_frames,
                vehicle_counts['total'],
                vehicle_counts['car'],
                vehicle_counts['bikes'],
                vehicle_counts['bus'],
                vehicle_counts['truck'],
                status,
                session_id
            )
            
            self.cursor.execute(query, values)
            self.connection.commit()
            
            print(f"✅ Session Updated! Total Vehicles: {vehicle_counts['total']}")
            return True
            
        except Error as e:
            print(f"❌ Error updating session: {e}")
            return False
    
    def get_session_summary(self, session_id):
        """
        Get session summary data
        
        Args:
            session_id: Session ID to fetch
            
        Returns:
            Dictionary with session data or None
        """
        try:
            query = "SELECT * FROM detection_sessions WHERE session_id = %s"
            self.cursor.execute(query, (session_id,))
            
            result = self.cursor.fetchone()
            if result:
                columns = [desc[0] for desc in self.cursor.description]
                return dict(zip(columns, result))
            return None
            
        except Error as e:
            print(f"❌ Error fetching session: {e}")
            return None
    
    def get_all_sessions(self, limit=10):
        """
        Get recent sessions
        
        Args:
            limit: Number of sessions to fetch
            
        Returns:
            List of session dictionaries
        """
        try:
            query = """
                SELECT session_id, video_name, start_time, 
                       total_unique_vehicles, total_cars, 
                       total_bikes, total_buses, total_trucks, status
                FROM detection_sessions 
                ORDER BY start_time DESC 
                LIMIT %s
            """
            self.cursor.execute(query, (limit,))
            
            results = self.cursor.fetchall()
            columns = [desc[0] for desc in self.cursor.description]
            
            sessions = []
            for row in results:
                sessions.append(dict(zip(columns, row)))
            
            return sessions
            
        except Error as e:
            print(f"❌ Error fetching sessions: {e}")
            return []
    
    def get_total_statistics(self):
        """
        Get overall statistics from all sessions
        
        Returns:
            Dictionary with total statistics
        """
        try:
            query = """
                SELECT 
                    COUNT(*) as total_sessions,
                    SUM(total_unique_vehicles) as total_vehicles,
                    SUM(total_cars) as total_cars,
                    SUM(total_bikes) as total_bikes,
                    SUM(total_buses) as total_buses,
                    SUM(total_trucks) as total_trucks,
                    AVG(total_unique_vehicles) as avg_vehicles_per_session
                FROM detection_sessions
                WHERE status = 'completed'
            """
            self.cursor.execute(query)
            
            result = self.cursor.fetchone()
            if result:
                columns = [desc[0] for desc in self.cursor.description]
                return dict(zip(columns, result))
            return None
            
        except Error as e:
            print(f"❌ Error fetching statistics: {e}")
            return None
    
    def test_connection(self):
        """
        Test database connection and display info
        """
        if self.connect():
            print("\n" + "="*50)
            print("DATABASE CONNECTION TEST")
            print("="*50)
            
            # Get table info
            self.cursor.execute("SHOW TABLES")
            tables = self.cursor.fetchall()
            print(f"📋 Available Tables: {len(tables)}")
            for table in tables:
                print(f"   - {table[0]}")
            
            # Get session count
            self.cursor.execute("SELECT COUNT(*) FROM detection_sessions")
            count = self.cursor.fetchone()[0]
            print(f"\n📊 Total Sessions in Database: {count}")
            
            print("="*50)
            self.disconnect()
            return True
        return False


# ============================================
# USAGE EXAMPLE (Testing ke liye)
# ============================================

if __name__ == "__main__":
    print("Testing Database Connection...\n")
    
    # Database manager create karo
    # IMPORTANT: Apna MySQL password daal do!
    db = DatabaseManager(
        host='localhost',
        user='mohdsultan',
        password='lucknow',  # ⚠️ APNA PASSWORD YAHA DAAL DO
        database='traffic_detection'
    )
    
    # Test connection
    db.test_connection()
    
    print("\n✅ Database Manager Ready!")
    print("💡 Isko vehicle detection code me import kar sakte ho!")
