"""
Tester för batteriövervakning
Verifierar simulering och övervakning
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from battery_monitor import BatterySimulator, BatteryMonitor
from database import BatteryDatabase

class TestBatterySimulator:
    """Testklasser för batteriövervakning"""
    
    @pytest.fixture
    def simulator(self):
        """Skapa en simulator för testning"""
        return BatterySimulator()
    
    def test_simulator_creation(self, simulator):
        """Testa att simulator skapas"""
        assert simulator is not None, "Simulator bör skapas"
        assert simulator.current_soc == 50.0, "Initial SoC bör vara 50%"
    
    def test_generate_reading(self, simulator):
        """Testa generering av telemetrimätning"""
        reading = simulator.generate_reading()
        
        assert 'voltage' in reading, "Mätning bör innehålla spänning"
        assert 'current' in reading, "Mätning bör innehålla ström"
        assert 'temperature' in reading, "Mätning bör innehålla temperatur"
        assert 'soc' in reading, "Mätning bör innehålla SoC"
        assert 'timestamp' in reading, "Mätning bör innehålla tidsstämpel"
    
    def test_reading_voltage_range(self, simulator):
        """Testa att spänning är inom rimliga gränser"""
        for _ in range(20):
            reading = simulator.generate_reading()
            assert 320 <= reading['voltage'] <= 420, "Spänning bör vara 320-420V"
    
    def test_reading_current_range(self, simulator):
        """Testa att ström är inom rimliga gränser"""
        for _ in range(20):
            reading = simulator.generate_reading()
            assert -300 <= reading['current'] <= 300, "Ström bör vara -300 till 300A"
    
    def test_reading_temperature_range(self, simulator):
        """Testa att temperatur är inom rimliga gränser"""
        for _ in range(20):
            reading = simulator.generate_reading()
            assert -10 <= reading['temperature'] <= 55, "Temperatur bör vara -10 till 55°C"
    
    def test_reading_soc_range(self, simulator):
        """Testa att SoC är inom 0-100%"""
        for _ in range(20):
            reading = simulator.generate_reading()
            assert 0 <= reading['soc'] <= 100, "SoC bör vara 0-100%"
    
    def test_generate_batch(self, simulator):
        """Testa generering av batch med mätningar"""
        batch = simulator.generate_batch(10)
        assert len(batch) == 10, "Batch bör innehålla 10 mätningar"
    
    def test_simulator_reset(self, simulator):
        """Testa återställning av simulator"""
        simulator.generate_reading()
        simulator.generate_reading()
        
        simulator.reset(soc=75.0, soh=85.0)
        
        assert simulator.current_soc == 75.0, "SoC bör återställas"
        assert simulator.current_soh == 85.0, "SoH bör återställas"
    
    def test_soc_changes_over_time(self, simulator):
        """Testa att SoC ändras över tid"""
        soc_values = []
        for _ in range(50):
            reading = simulator.generate_reading()
            soc_values.append(reading['soc'])
        
        # SoC bör variera (inte alla samma värde)
        assert len(set(soc_values)) > 1, "SoC bör variera över tid"


class TestBatteryMonitor:
    """Testklasser för batteriövervakning"""
    
    @pytest.fixture
    def monitor(self):
        """Skapa en monitor med temporär databas"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, 'test.db')
            db = BatteryDatabase(db_path)
            monitor = BatteryMonitor(db)
            yield monitor
    
    def test_monitor_creation(self, monitor):
        """Testa att monitor skapas"""
        assert monitor is not None, "Monitor bör skapas"
        assert monitor.db is not None, "Monitor bör ha databaskoppling"
    
    def test_record_reading(self, monitor):
        """Testa registrering av mätning"""
        reading_id = monitor.record_reading(400.0, 50.0, 25.0, 80.0, 95.0)
        assert reading_id > 0, "Registrering bör returnera ett ID"
    
    def test_generate_demo_data(self, monitor):
        """Testa generering av demonstrationsdata"""
        count = monitor.generate_demo_data(50)
        assert count == 50, "Bör generera 50 mätningar"
    
    def test_get_status(self, monitor):
        """Testa hämtning av status"""
        monitor.record_reading(400.0, 50.0, 25.0, 80.0, 95.0)
        status = monitor.get_status()
        
        assert 'voltage' in status, "Status bör innehålla spänning"
        assert status['voltage'] == 400.0, "Spänning bör matcha"
    
    def test_get_status_empty(self, monitor):
        """Testa status när ingen data finns"""
        status = monitor.get_status()
        assert 'message' in status, "Bör visa meddelande när ingen data finns"
    
    def test_get_health_summary(self, monitor):
        """Testa hämtning av hälsosammanfattning"""
        monitor.generate_demo_data(20)
        summary = monitor.get_health_summary()
        
        assert 'avg_voltage' in summary, "Sammanfattning bör innehålla genomsnittsspänning"
        assert 'total_readings' in summary, "Sammanfattning bör innehålla antal mätningar"
        assert summary['total_readings'] == 20, "Bör ha 20 mätningar"
