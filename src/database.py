"""
Databasmodul för EV Battery Monitor
Hanterar lagring och hämtning av batteridata
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
import os

class BatteryDatabase:
    """Klass för att hantera databaskommunikation"""
    
    def __init__(self, db_path: str = "data/battery.db"):
        """
        Initialisera databaskopplingen
        
        Args:
            db_path: Sökväg till SQLite-databasen
        """
        self.db_path = db_path
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Skapa databastabeller om de inte finns"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Skapa telemetri-tabell
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS battery_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                voltage REAL NOT NULL,
                current REAL NOT NULL,
                temperature REAL NOT NULL,
                soc REAL NOT NULL,
                soh REAL
            )
        """)
        
        # Skapa sessioner-tabell
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS battery_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_type TEXT NOT NULL,
                start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                end_time DATETIME,
                start_soc REAL NOT NULL,
                end_soc REAL,
                start_soh REAL NOT NULL,
                end_soh REAL,
                energy_consumed REAL,
                avg_temperature REAL
            )
        """)
        
        conn.commit()
        conn.close()
    
    def insert_telemetry(self, voltage: float, current: float, 
                        temperature: float, soc: float, soh: Optional[float] = None) -> int:
        """
        Lägg till telemetrimätning i databasen
        
        Args:
            voltage: Spänning (V)
            current: Ström (A)
            temperature: Temperatur (°C)
            soc: State of Charge (%)
            soh: State of Health (%)
            
        Returns:
            ID för den insatta raden
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO battery_telemetry (voltage, current, temperature, soc, soh)
            VALUES (?, ?, ?, ?, ?)
        """, (voltage, current, temperature, soc, soh))
        
        conn.commit()
        row_id = cursor.lastrowid
        conn.close()
        
        return row_id
    
    def get_latest_telemetry(self) -> Optional[dict]:
        """
        Hämta senaste telemetrimätningen
        
        Returns:
            Dict med senaste mätningen eller None
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM battery_telemetry 
            ORDER BY timestamp DESC LIMIT 1
        """)
        
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_telemetry_history(self, limit: int = 100) -> List[dict]:
        """
        Hämta historik över telemetrimätningar
        
        Args:
            limit: Antal mätningar att hämta
            
        Returns:
            Lista med telemetrimätningar
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM battery_telemetry 
            ORDER BY timestamp DESC LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> dict:
        """
        Beräkna statistik från telemetridata
        
        Returns:
            Dict med genomsnitt, min och max värden
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                AVG(voltage) as avg_voltage,
                MIN(voltage) as min_voltage,
                MAX(voltage) as max_voltage,
                AVG(temperature) as avg_temp,
                MIN(temperature) as min_temp,
                MAX(temperature) as max_temp,
                AVG(soc) as avg_soc,
                AVG(soh) as avg_soh,
                COUNT(*) as total_readings
            FROM battery_telemetry
        """)
        
        result = cursor.fetchone()
        conn.close()
        
        return {
            'avg_voltage': result[0],
            'min_voltage': result[1],
            'max_voltage': result[2],
            'avg_temperature': result[3],
            'min_temperature': result[4],
            'max_temperature': result[5],
            'avg_soc': result[6],
            'avg_soh': result[7],
            'total_readings': result[8]
        }
    
    def start_session(self, session_type: str, start_soc: float, start_soh: float) -> int:
        """
        Starta en ny batterisession
        
        Args:
            session_type: 'charging' eller 'discharging'
            start_soc: Initial State of Charge
            start_soh: Initial State of Health
            
        Returns:
            Session ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO battery_sessions (session_type, start_soc, start_soh)
            VALUES (?, ?, ?)
        """, (session_type, start_soc, start_soh))
        
        conn.commit()
        session_id = cursor.lastrowid
        conn.close()
        
        return session_id
    
    def end_session(self, session_id: int, end_soc: float, end_soh: float, 
                   energy_consumed: Optional[float] = None, avg_temp: Optional[float] = None):
        """
        Avsluta en batterisession
        
        Args:
            session_id: Session ID
            end_soc: Slutlig State of Charge
            end_soh: Slutlig State of Health
            energy_consumed: Energi förbrukad
            avg_temp: Genomsnittlig temperatur
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE battery_sessions 
            SET end_time = CURRENT_TIMESTAMP, 
                end_soc = ?, 
                end_soh = ?,
                energy_consumed = ?,
                avg_temperature = ?
            WHERE id = ?
        """, (end_soc, end_soh, energy_consumed, avg_temp, session_id))
        
        conn.commit()
        conn.close()
    
    def get_sessions(self, limit: int = 50) -> List[dict]:
        """
        Hämta tidigare batterisessioner
        
        Args:
            limit: Antal sessioner att hämta
            
        Returns:
            Lista med sessioner
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM battery_sessions 
            ORDER BY start_time DESC LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def clear_all_data(self):
        """Radera all data från databasen (för testning)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM battery_telemetry")
        cursor.execute("DELETE FROM battery_sessions")
        
        conn.commit()
        conn.close()
