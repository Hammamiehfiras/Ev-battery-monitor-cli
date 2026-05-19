"""
Tester för SoH-kalkylatorn
Verifierar att beräkningar är korrekta
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from soh_calculator import SoHCalculator

class TestSoHCalculator:
    """Testklasser för SoH-beräkningar"""
    
    @pytest.fixture
    def calculator(self):
        """Skapa en kalkylator för testning"""
        return SoHCalculator()
    
    def test_calculate_soh_nominal_conditions(self, calculator):
        """Testa SoH-beräkning under nominella förhållanden"""
        # Under ideala förhållanden bör SoH vara högt
        soh = calculator.calculate_soh(
            voltage=400.0,
            current=0.0,
            temperature=25.0,
            cycle_count=10
        )
        assert soh > 90, "SoH bör vara högt under nominella förhållanden"
    
    def test_calculate_soh_low_voltage(self, calculator):
        """Testa att låg spänning minskar SoH"""
        soh_high = calculator.calculate_soh(400.0, 0.0, 25.0, 10)
        soh_low = calculator.calculate_soh(350.0, 0.0, 25.0, 10)
        assert soh_low < soh_high, "Låg spänning bör minska SoH"
    
    def test_calculate_soh_high_temperature(self, calculator):
        """Testa att höga temperaturer påverkar SoH"""
        soh_normal = calculator.calculate_soh(400.0, 0.0, 25.0, 10)
        soh_hot = calculator.calculate_soh(400.0, 0.0, 50.0, 10)
        assert soh_hot < soh_normal, "Höga temperaturer bör minska SoH"
    
    def test_calculate_soh_high_current(self, calculator):
        """Testa att höga strömmar påverkar SoH"""
        soh_low_current = calculator.calculate_soh(400.0, 50.0, 25.0, 10)
        soh_high_current = calculator.calculate_soh(400.0, 200.0, 25.0, 10)
        assert soh_high_current < soh_low_current, "Höga strömmar bör minska SoH"
    
    def test_calculate_soh_many_cycles(self, calculator):
        """Testa att många cykler minskar SoH"""
        soh_few = calculator.calculate_soh(400.0, 0.0, 25.0, 10)
        soh_many = calculator.calculate_soh(400.0, 0.0, 25.0, 500)
        assert soh_many < soh_few, "Många cykler bör minska SoH"
    
    def test_calculate_soh_range(self, calculator):
        """Testa att SoH är inom 0-100%"""
        for voltage in [320, 350, 400, 420]:
            for current in [-200, 0, 200]:
                for temp in [-10, 25, 50]:
                    soh = calculator.calculate_soh(voltage, current, temp, 100)
                    assert 0 <= soh <= 100, f"SoH måste vara 0-100%, fick {soh}"
    
    def test_predict_remaining_range(self, calculator):
        """Testa räckviddsförutsägelse"""
        range_full = calculator.predict_remaining_range(100, 100)
        range_half = calculator.predict_remaining_range(50, 100)
        range_low = calculator.predict_remaining_range(10, 100)
        
        assert range_full > range_half > range_low, "Räckvidd bör öka med SoC"
    
    def test_predict_remaining_range_degraded_battery(self, calculator):
        """Testa räckvidd för försämrad batteri"""
        range_good = calculator.predict_remaining_range(100, 100)
        range_degraded = calculator.predict_remaining_range(100, 80)
        
        assert range_degraded < range_good, "Försämrad batteri bör ge mindre räckvidd"
    
    def test_get_health_status_excellent(self, calculator):
        """Testa hälsostatus för utmärkt batteri"""
        status, desc = calculator.get_health_status(95)
        assert status == "Utmärkt", "95% SoH bör vara Utmärkt"
    
    def test_get_health_status_good(self, calculator):
        """Testa hälsostatus för bra batteri"""
        status, desc = calculator.get_health_status(85)
        assert status == "Bra", "85% SoH bör vara Bra"
    
    def test_get_health_status_poor(self, calculator):
        """Testa hälsostatus för dåligt batteri"""
        status, desc = calculator.get_health_status(55)
        assert status == "Dålig", "55% SoH bör vara Dålig"
    
    def test_get_health_status_critical(self, calculator):
        """Testa hälsostatus för kritiskt batteri"""
        status, desc = calculator.get_health_status(40)
        assert status == "Kritisk", "40% SoH bör vara Kritisk"
    
    def test_get_recommendations_low_charge(self, calculator):
        """Testa rekommendationer för låg laddning"""
        recommendations = calculator.get_recommendations(15, 90, 25)
        assert any("ladda" in rec.lower() for rec in recommendations), \
            "Bör rekommendera laddning vid låg SoC"
    
    def test_get_recommendations_high_temperature(self, calculator):
        """Testa rekommendationer för höga temperaturer"""
        recommendations = calculator.get_recommendations(50, 90, 50)
        assert any("varmt" in rec.lower() for rec in recommendations), \
            "Bör varna för höga temperaturer"
    
    def test_get_recommendations_low_health(self, calculator):
        """Testa rekommendationer för dålig hälsa"""
        recommendations = calculator.get_recommendations(50, 65, 25)
        assert any("service" in rec.lower() or "byte" in rec.lower() for rec in recommendations), \
            "Bör rekommendera service vid låg SoH"
    
    def test_estimate_cycles_remaining(self, calculator):
        """Testa uppskattning av återstående cykler"""
        cycles_good = calculator.estimate_cycles_remaining(95)
        cycles_poor = calculator.estimate_cycles_remaining(82)
        
        assert cycles_good > cycles_poor, "Bättre batteri bör ha fler cykler kvar"
    
    def test_estimate_cycles_remaining_end_of_life(self, calculator):
        """Testa cykler för batteri vid slutet av livslängden"""
        cycles = calculator.estimate_cycles_remaining(80)
        assert cycles == 0, "Batteri vid 80% SoH bör ha 0 cykler kvar"
    
    def test_calculate_battery_age(self, calculator):
        """Testa batteriåldersberäkning"""
        age_new = calculator.calculate_battery_age(410.0, 410.0)
        age_old = calculator.calculate_battery_age(380.0, 410.0)
        
        assert age_new < age_old, "Nyare batteri bör ha lägre ålder"
        assert age_new == 0, "Helt nytt batteri bör ha ålder 0%"
    
    def test_calculate_battery_age_range(self, calculator):
        """Testa att batteriålder är inom 0-100%"""
        age = calculator.calculate_battery_age(380.0, 410.0)
        assert 0 <= age <= 100, f"Ålder måste vara 0-100%, fick {age}"
