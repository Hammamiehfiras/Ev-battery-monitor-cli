"""
Batteriövervakning och simulering
Simulerar realistisk batteridata för testning och demonstration
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict

class BatterySimulator:
    """Simulerar realistisk EV-batteridata"""
    
    def __init__(self, initial_soc: float = 50.0, initial_soh: float = 95.0):
        """
        Initialisera simulatorn
        
        Args:
            initial_soc: Initial State of Charge (%)
            initial_soh: Initial State of Health (%)
        """
        self.current_soc = initial_soc
        self.current_soh = initial_soh
        self.base_voltage = 380.0
        self.base_temperature = 25.0
        self.cycle_phase = "idle"  # idle, charging, discharging
        self.phase_duration = 0
    
    def generate_reading(self) -> Dict:
        """
        Generera en realistisk telemetrimätning
        
        Returns:
            Dict med spänning, ström, temperatur, SoC
        """
        # Simulera fasövergångar
        self._update_phase()
        
        # Generera telemetridata baserat på fas
        voltage = self._generate_voltage()
        current = self._generate_current()
        temperature = self._generate_temperature()
        soc = self._update_soc()
        
        return {
            'voltage': round(voltage, 2),
            'current': round(current, 2),
            'temperature': round(temperature, 2),
            'soc': round(soc, 2),
            'timestamp': datetime.now().isoformat()
        }
    
    def _update_phase(self):
        """Uppdatera simulationsfasen"""
        self.phase_duration += 1
        
        # Byt fas var 10-20:e iteration
        if self.phase_duration > random.randint(10, 20):
            phases = ["idle", "charging", "discharging"]
            self.cycle_phase = random.choice(phases)
            self.phase_duration = 0
    
    def _generate_voltage(self) -> float:
        """Generera spänning baserat på fas"""
        voltage = self.base_voltage
        
        if self.cycle_phase == "charging":
            # Spänning ökar vid laddning
            voltage = self.base_voltage + 20 * (self.current_soc / 100)
            voltage += random.uniform(-2, 2)
        elif self.cycle_phase == "discharging":
            # Spänning minskar vid urladdning
            voltage = self.base_voltage - 10 * ((100 - self.current_soc) / 100)
            voltage += random.uniform(-1.5, 1.5)
        else:
            # Vilande läge
            voltage = self.base_voltage + 5 * (self.current_soc / 100)
            voltage += random.uniform(-0.5, 0.5)
        
        # Begränsa till realistiska värden
        return max(320, min(420, voltage))
    
    def _generate_current(self) -> float:
        """Generera ström baserat på fas"""
        if self.cycle_phase == "charging":
            # Laddningsström: 50-200A
            current = 100 + random.uniform(0, 100)
            # Minska ström när SoC närmar sig 100%
            current *= 1 - ((self.current_soc / 100) ** 2) * 0.5
        elif self.cycle_phase == "discharging":
            # Urladdningsström: -50 till -150A
            current = -(50 + random.uniform(0, 100))
        else:
            # Parasitär strömförbrukning
            current = random.uniform(-2, 2)
        
        return current
    
    def _generate_temperature(self) -> float:
        """Generera temperatur baserat på ström och fas"""
        temperature = self.base_temperature
        
        # Temperatur ökar med strömbelastning
        current_magnitude = abs(self._generate_current())
        temperature += (current_magnitude / 200) * 10
        
        # Lägg till omgivningstemperaturvariation
        temperature += random.uniform(-5, 5)
        
        # Begränsa till realistiska värden
        return max(-10, min(55, temperature))
    
    def _update_soc(self) -> float:
        """Uppdatera State of Charge"""
        if self.cycle_phase == "charging":
            # Öka SoC vid laddning
            self.current_soc += random.uniform(0.3, 0.7)
        elif self.cycle_phase == "discharging":
            # Minska SoC vid urladdning
            self.current_soc -= random.uniform(0.2, 0.5)
        
        # Begränsa SoC till 0-100%
        self.current_soc = max(0, min(100, self.current_soc))
        
        return self.current_soc
    
    def generate_batch(self, count: int) -> List[Dict]:
        """
        Generera en batch med telemetrimätningar
        
        Args:
            count: Antal mätningar att generera
            
        Returns:
            Lista med telemetrimätningar
        """
        readings = []
        for _ in range(count):
            readings.append(self.generate_reading())
        return readings
    
    def reset(self, soc: float = 50.0, soh: float = 95.0):
        """
        Återställ simulatorn
        
        Args:
            soc: Initial SoC
            soh: Initial SoH
        """
        self.current_soc = soc
        self.current_soh = soh
        self.cycle_phase = "idle"
        self.phase_duration = 0


class BatteryMonitor:
    """Huvudklass för batteriövervakning"""
    
    def __init__(self, database):
        """
        Initialisera övervakaren
        
        Args:
            database: Databasobjekt för lagring
        """
        self.db = database
        self.simulator = BatterySimulator()
    
    def record_reading(self, voltage: float, current: float, 
                      temperature: float, soc: float, soh: float = None) -> int:
        """
        Registrera en telemetrimätning
        
        Args:
            voltage: Spänning (V)
            current: Ström (A)
            temperature: Temperatur (°C)
            soc: State of Charge (%)
            soh: State of Health (%)
            
        Returns:
            ID för den registrerade mätningen
        """
        return self.db.insert_telemetry(voltage, current, temperature, soc, soh)
    
    def generate_demo_data(self, count: int = 100) -> int:
        """
        Generera demonstrationsdata
        
        Args:
            count: Antal mätningar att generera
            
        Returns:
            Antal genererade mätningar
        """
        readings = self.simulator.generate_batch(count)
        
        for reading in readings:
            self.db.insert_telemetry(
                voltage=reading['voltage'],
                current=reading['current'],
                temperature=reading['temperature'],
                soc=reading['soc']
            )
        
        return len(readings)
    
    def get_status(self) -> Dict:
        """
        Hämta aktuell batteriestatus
        
        Returns:
            Dict med aktuell status
        """
        latest = self.db.get_latest_telemetry()
        
        if not latest:
            return {
                'status': 'Ingen data',
                'message': 'Ingen telemetridata tillgänglig'
            }
        
        return {
            'voltage': latest['voltage'],
            'current': latest['current'],
            'temperature': latest['temperature'],
            'soc': latest['soc'],
            'soh': latest['soh'],
            'timestamp': latest['timestamp']
        }
    
    def get_health_summary(self) -> Dict:
        """
        Hämta sammanfattning av batteriets hälsa
        
        Returns:
            Dict med hälsosammanfattning
        """
        stats = self.db.get_statistics()
        
        return {
            'avg_voltage': stats['avg_voltage'],
            'avg_temperature': stats['avg_temperature'],
            'avg_soc': stats['avg_soc'],
            'avg_soh': stats['avg_soh'],
            'total_readings': stats['total_readings'],
            'min_voltage': stats['min_voltage'],
            'max_voltage': stats['max_voltage'],
            'min_temperature': stats['min_temperature'],
            'max_temperature': stats['max_temperature']
        }
