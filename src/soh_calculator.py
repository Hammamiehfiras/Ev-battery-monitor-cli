"""
SoH (State of Health) Kalkylator
Beräknar batteriets hälsa baserat på telemetridata
"""

import numpy as np
from typing import Tuple, Optional

class SoHCalculator:
    """Klass för att beräkna och förutsäga batteriets hälsa"""
    
    # Referensvärden för en ny batteri
    NOMINAL_VOLTAGE = 400.0  # Nominell spänning (V)
    NOMINAL_CAPACITY = 100.0  # Nominell kapacitet (Ah)
    NOMINAL_TEMP = 25.0  # Referenstemperatur (°C)
    
    def __init__(self):
        """Initialisera kalkylatorn"""
        self.voltage_degradation_rate = 0.0005  # Spänningsnedbrytning per cykel
        self.temp_sensitivity = 0.02  # Temperaturberoende
    
    def calculate_soh(self, voltage: float, current: float, 
                     temperature: float, cycle_count: int = 100) -> float:
        """
        Beräkna State of Health (SoH) baserat på telemetridata
        
        Använder en regressionsmodell som tar hänsyn till:
        - Spänningsnedbrytning
        - Temperaturpåverkan
        - Strömbelastning
        
        Args:
            voltage: Aktuell spänning (V)
            current: Aktuell ström (A)
            temperature: Aktuell temperatur (°C)
            cycle_count: Ungefärligt antal laddningscykler
            
        Returns:
            SoH värde (0-100%)
        """
        # Normalisera spänning
        voltage_ratio = voltage / self.NOMINAL_VOLTAGE
        
        # Beräkna spänningsdegradation
        voltage_degradation = 1.0 - (self.voltage_degradation_rate * cycle_count)
        voltage_degradation = max(0.5, min(1.0, voltage_degradation))
        
        # Temperaturpåverkan (optimal omkring 25°C)
        temp_deviation = abs(temperature - self.NOMINAL_TEMP)
        temp_factor = 1.0 - (self.temp_sensitivity * (temp_deviation / 10.0))
        temp_factor = max(0.7, min(1.0, temp_factor))
        
        # Strömbelastningspåverkan
        current_magnitude = abs(current)
        current_stress = 1.0 - (current_magnitude / 300.0) * 0.1
        current_stress = max(0.8, min(1.0, current_stress))
        
        # Kombinera faktorer med viktning
        soh = (
            voltage_ratio * 0.4 +
            voltage_degradation * 0.3 +
            temp_factor * 0.2 +
            current_stress * 0.1
        ) * 100
        
        # Säkerställ att SoH är mellan 0-100%
        soh = max(0, min(100, soh))
        
        return round(soh, 2)
    
    def predict_remaining_range(self, soc: float, soh: float, 
                               nominal_range: float = 400.0) -> float:
        """
        Förutsäg återstående körsträcka
        
        Args:
            soc: State of Charge (%)
            soh: State of Health (%)
            nominal_range: Nominell räckvidd (km)
            
        Returns:
            Förutsagd räckvidd (km)
        """
        # Räckvidd beror på både SoC och SoH
        effective_range = nominal_range * (soh / 100.0)
        remaining_range = effective_range * (soc / 100.0)
        
        return round(remaining_range, 1)
    
    def get_health_status(self, soh: float) -> Tuple[str, str]:
        """
        Klassificera batteriets hälsostatus
        
        Args:
            soh: State of Health (%)
            
        Returns:
            Tuple med (status_namn, beskrivning)
        """
        if soh >= 90:
            return ("Utmärkt", "Batteriet är i mycket bra skick")
        elif soh >= 80:
            return ("Bra", "Batteriet fungerar normalt")
        elif soh >= 70:
            return ("Godtagbar", "Batteriet börjar visa tecken på åldring")
        elif soh >= 60:
            return ("Försämrad", "Batteriet rekommenderas för service")
        elif soh >= 50:
            return ("Dålig", "Batteriet bör bytas snart")
        else:
            return ("Kritisk", "Batteriet måste bytas omedelbar")
    
    def get_recommendations(self, soc: float, soh: float, 
                           temperature: float) -> list:
        """
        Ge rekommendationer baserat på batteristatus
        
        Args:
            soc: State of Charge (%)
            soh: State of Health (%)
            temperature: Aktuell temperatur (°C)
            
        Returns:
            Lista med rekommendationer
        """
        recommendations = []
        
        # SoC-rekommendationer
        if soc < 20:
            recommendations.append("⚠️  Låg laddning - ladda batteriet snart")
        elif soc > 95:
            recommendations.append("ℹ️  Batteriet är nästan fulladdat")
        
        # SoH-rekommendationer
        if soh < 70:
            recommendations.append("🔧 Batteriet behöver service eller byte")
        elif soh < 80:
            recommendations.append("📊 Batteriet börjar åldras - planera för framtida byte")
        
        # Temperaturrekommendationer
        if temperature < 0:
            recommendations.append("❄️  Mycket kallt - batteriprestanda kan minska")
        elif temperature > 45:
            recommendations.append("🔥 Mycket varmt - kyla batteriet för att förlånga livslängden")
        elif temperature < 10 or temperature > 35:
            recommendations.append("🌡️  Temperatur utanför optimal område (15-30°C)")
        
        if not recommendations:
            recommendations.append("✅ Batteriet är i bra skick - fortsätt normal användning")
        
        return recommendations
    
    def estimate_cycles_remaining(self, soh: float, 
                                 degradation_rate: float = 0.005) -> int:
        """
        Uppskatta återstående laddningscykler
        
        Args:
            soh: Aktuell State of Health (%)
            degradation_rate: Nedbrytningshastighet per cykel (%)
            
        Returns:
            Ungefärligt antal cykler innan batteriet når 80% SoH
        """
        end_of_life_soh = 80.0
        
        if soh <= end_of_life_soh:
            return 0
        
        cycles_remaining = (soh - end_of_life_soh) / degradation_rate
        
        return int(cycles_remaining)
    
    def calculate_battery_age(self, voltage: float, 
                             initial_voltage: float = 410.0) -> float:
        """
        Uppskatta batteriets ålder baserat på spänning
        
        Args:
            voltage: Aktuell spänning
            initial_voltage: Initial spänning för ny batteri
            
        Returns:
            Uppskattad ålder i procent (0-100%)
        """
        voltage_loss = initial_voltage - voltage
        age_percentage = (voltage_loss / (initial_voltage * 0.2)) * 100
        
        return round(max(0, min(100, age_percentage)), 1)
