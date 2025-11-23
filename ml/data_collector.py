import sqlite3
import logging
import os
from datetime import datetime

class DataCollector:
    """
    Collects race data for Machine Learning training.
    Logs opponent telemetry and strategy decisions to SQLite.
    """
    
    def __init__(self, db_path="race_data.db"):
        self.db_path = db_path
        self.conn = None
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._init_db()
        
    def _init_db(self):
        """Initialize SQLite database and tables"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = self.conn.cursor()
            
            # Table for lap-by-lap data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS lap_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    car_index INTEGER,
                    lap_number INTEGER,
                    tire_compound INTEGER,
                    tire_age INTEGER,
                    last_lap_time REAL,
                    position INTEGER,
                    gap_ahead REAL,
                    weather INTEGER,
                    track_temp REAL,
                    pitted INTEGER  -- Target variable: 1 if pitted THIS lap, 0 otherwise
                )
            ''')
            self.conn.commit()
            logging.info(f"ML Data Collector initialized. DB: {self.db_path}")
        except Exception as e:
            logging.error(f"Failed to init ML database: {e}")
            
    def log_lap(self, car_index, lap_number, tire_compound, tire_age, 
                last_lap_time, position, gap_ahead, weather, track_temp, pitted):
        """Log a single lap record"""
        if not self.conn:
            return
            
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO lap_data (
                    session_id, car_index, lap_number, tire_compound, tire_age,
                    last_lap_time, position, gap_ahead, weather, track_temp, pitted
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.session_id, car_index, lap_number, tire_compound, tire_age,
                last_lap_time, position, gap_ahead, weather, track_temp, 1 if pitted else 0
            ))
            self.conn.commit()
        except Exception as e:
            logging.error(f"Failed to log lap data: {e}")

    def close(self):
        if self.conn:
            self.conn.close()
