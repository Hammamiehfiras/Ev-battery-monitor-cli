"""
Tester för databasmodulen
Verifierar lagring och hämtning av data
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database import BatteryDatabase

class TestBatteryDatabase:
    """Testklasser för databaskommunikation"""
    
    @pytest.fixture
    def temp_db(self):
        """Skapa en temporär databas för testning"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, 'test.db')
            db = BatteryDatabase(db_path)
            yield db
    
    def test_database_creation(self, temp_db):
        """Testa att databas skapas korrekt"""
        assert os.path.exists(temp_db.db_path), "Databas-fil bör existera"
    
    def test_insert_telemetry(self, temp_db):
        """Testa insättning av telemetridata"""
        row_id = temp_db.insert_telemetry(
            voltage=400.0,
            current=50.0,
            temperature=25.0,
            soc=80.0,
            soh=95.0
        )
        assert row_id > 0, "Insättning bör returnera ett positivt ID"
    
    def test_get_latest_telemetry(self, temp_db):
        """Testa hämtning av senaste telemetri"""
        temp_db.insert_telemetry(400.0, 50.0, 25.0, 80.0, 95.0)
        latest = temp_db.get_latest_telemetry()
        
        assert latest is not None, "Senaste telemetri bör existera"
        assert latest['voltage'] == 400.0, "Spänning bör matcha"
        assert latest['soc'] == 80.0, "SoC bör matcha"
    
    def test_get_telemetry_history(self, temp_db):
        """Testa hämtning av telemetrihistorik"""
        # Lägg in flera mätningar
        for i in range(5):
            temp_db.insert_telemetry(400.0 + i, 50.0, 25.0, 80.0 - i, 95.0)
        
        history = temp_db.get_telemetry_history(limit=10)
        assert len(history) == 5, "Bör hämta alla 5 mätningar"
    
    def test_get_telemetry_history_limit(self, temp_db):
        """Testa limit-parameter för telemetrihistorik"""
        for i in range(10):
            temp_db.insert_telemetry(400.0, 50.0, 25.0, 80.0, 95.0)
        
        history = temp_db.get_telemetry_history(limit=5)
        assert len(history) == 5, "Bör respektera limit-parameter"
    
    def test_get_statistics(self, temp_db):
        """Testa statistikberäkning"""
        temp_db.insert_telemetry(400.0, 50.0, 25.0, 80.0, 95.0)
        temp_db.insert_telemetry(390.0, 60.0, 30.0, 70.0, 90.0)
        
        stats = temp_db.get_statistics()
        
        assert stats['total_readings'] == 2, "Bör ha 2 mätningar"
        assert stats['avg_voltage'] == pytest.approx(395.0, rel=0.1), "Genomsnittsspänning bör vara ~395V"
        assert stats['avg_soc'] == pytest.approx(75.0, rel=0.1), "Genomsnittlig SoC bör vara ~75%"
    
    def test_start_session(self, temp_db):
        """Testa start av batterisession"""
        session_id = temp_db.start_session('charging', 50.0, 90.0)
        assert session_id > 0, "Session-ID bör vara positivt"
    
    def test_end_session(self, temp_db):
        """Testa avslutning av batterisession"""
        session_id = temp_db.start_session('charging', 50.0, 90.0)
        temp_db.end_session(session_id, 100.0, 91.0, 50.0, 28.0)
        
        sessions = temp_db.get_sessions(limit=1)
        assert len(sessions) > 0, "Sessionen bör finnas"
        assert sessions[0]['end_soc'] == 100.0, "Slutlig SoC bör matcha"
    
    def test_get_sessions(self, temp_db):
        """Testa hämtning av sessioner"""
        temp_db.start_session('charging', 50.0, 90.0)
        temp_db.start_session('discharging', 100.0, 91.0)
        
        sessions = temp_db.get_sessions(limit=10)
        assert len(sessions) == 2, "Bör hämta båda sessionerna"
    
    def test_clear_all_data(self, temp_db):
        """Testa radering av all data"""
        temp_db.insert_telemetry(400.0, 50.0, 25.0, 80.0, 95.0)
        temp_db.start_session('charging', 50.0, 90.0)
        
        temp_db.clear_all_data()
        
        history = temp_db.get_telemetry_history()
        sessions = temp_db.get_sessions()
        
        assert len(history) == 0, "Telemetrihistorik bör vara tom"
        assert len(sessions) == 0, "Sessioner bör vara tomma"
    
    def test_insert_telemetry_without_soh(self, temp_db):
        """Testa insättning utan SoH"""
        row_id = temp_db.insert_telemetry(400.0, 50.0, 25.0, 80.0)
        assert row_id > 0, "Insättning utan SoH bör fungera"
        
        latest = temp_db.get_latest_telemetry()
        assert latest['soh'] is None, "SoH bör vara None"
    
    def test_multiple_inserts(self, temp_db):
        """Testa flera insättningar"""
        for i in range(100):
            temp_db.insert_telemetry(
                voltage=400.0 + (i % 10),
                current=50.0 + (i % 20),
                temperature=25.0 + (i % 15),
                soc=80.0 - (i % 30),
                soh=95.0 - (i % 10)
            )
        
        history = temp_db.get_telemetry_history(limit=200)
        assert len(history) == 100, "Bör ha 100 mätningar"
