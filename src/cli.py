"""
CLI-gränssnitt för EV Battery Monitor
Användarinteraktion via kommandoraden
"""

import click
from tabulate import tabulate
from database import BatteryDatabase
from battery_monitor import BatteryMonitor
from soh_calculator import SoHCalculator

# Initialisera komponenter
db = BatteryDatabase()
monitor = BatteryMonitor(db)
calculator = SoHCalculator()

@click.group()
def cli():
    """EV Battery Monitor - Övervaka och analysera batteriets hälsa"""
    pass

@cli.command()
@click.option('--voltage', type=float, prompt='Spänning (V)', help='Batteriets spänning')
@click.option('--current', type=float, prompt='Ström (A)', help='Batteriets ström')
@click.option('--temperature', type=float, prompt='Temperatur (°C)', help='Batteriets temperatur')
@click.option('--soc', type=float, prompt='SoC (%)', help='State of Charge')
def record(voltage, current, temperature, soc):
    """Registrera en manuell telemetrimätning"""
    
    # Beräkna SoH
    soh = calculator.calculate_soh(voltage, current, temperature)
    
    # Registrera i databas
    reading_id = monitor.record_reading(voltage, current, temperature, soc, soh)
    
    # Visa resultat
    click.echo(f"\n✅ Mätning registrerad (ID: {reading_id})")
    click.echo(f"   Spänning: {voltage} V")
    click.echo(f"   Ström: {current} A")
    click.echo(f"   Temperatur: {temperature} °C")
    click.echo(f"   SoC: {soc} %")
    click.echo(f"   SoH: {soh} %")
    
    # Visa rekommendationer
    recommendations = calculator.get_recommendations(soc, soh, temperature)
    click.echo("\n📋 Rekommendationer:")
    for rec in recommendations:
        click.echo(f"   {rec}")

@cli.command()
def status():
    """Visa aktuell batteriestatus"""
    
    status_data = monitor.get_status()
    
    if status_data.get('message'):
        click.echo(f"⚠️  {status_data['message']}")
        return
    
    click.echo("\n" + "="*50)
    click.echo("AKTUELL BATTERIESTATUS")
    click.echo("="*50)
    
    # Visa telemetridata
    click.echo(f"\n📊 Telemetri:")
    click.echo(f"   Spänning:     {status_data['voltage']} V")
    click.echo(f"   Ström:        {status_data['current']} A")
    click.echo(f"   Temperatur:   {status_data['temperature']} °C")
    click.echo(f"   SoC:          {status_data['soc']} %")
    click.echo(f"   SoH:          {status_data['soh']} %")
    click.echo(f"   Tidsstämpel:  {status_data['timestamp']}")
    
    # Visa hälsostatus
    if status_data['soh']:
        health_status, description = calculator.get_health_status(status_data['soh'])
        click.echo(f"\n🏥 Hälsostatus: {health_status}")
        click.echo(f"   {description}")
        
        # Visa räckvidd
        range_km = calculator.predict_remaining_range(
            status_data['soc'], 
            status_data['soh']
        )
        click.echo(f"\n🛣️  Uppskattad räckvidd: {range_km} km")
        
        # Visa rekommendationer
        recommendations = calculator.get_recommendations(
            status_data['soc'], 
            status_data['soh'], 
            status_data['temperature']
        )
        click.echo(f"\n💡 Rekommendationer:")
        for rec in recommendations:
            click.echo(f"   {rec}")
    
    click.echo("\n" + "="*50)

@cli.command()
@click.option('--limit', default=20, help='Antal mätningar att visa')
def history(limit):
    """Visa telemetrihistorik"""
    
    readings = db.get_telemetry_history(limit)
    
    if not readings:
        click.echo("⚠️  Ingen telemetridata tillgänglig")
        return
    
    # Formatera data för tabell
    table_data = []
    for reading in reversed(readings):
        table_data.append([
            reading['id'],
            reading['timestamp'][:19],
            f"{reading['voltage']:.2f}",
            f"{reading['current']:.2f}",
            f"{reading['temperature']:.2f}",
            f"{reading['soc']:.2f}",
            f"{reading['soh']:.2f}" if reading['soh'] else "N/A"
        ])
    
    click.echo("\n📈 TELEMETRIHISTORIK")
    click.echo(tabulate(
        table_data,
        headers=['ID', 'Tidsstämpel', 'Spänning (V)', 'Ström (A)', 'Temp (°C)', 'SoC (%)', 'SoH (%)'],
        tablefmt='grid'
    ))

@cli.command()
def statistics():
    """Visa statistik över batteridata"""
    
    stats = db.get_statistics()
    
    if not stats['total_readings']:
        click.echo("⚠️  Ingen data tillgänglig för statistik")
        return
    
    click.echo("\n" + "="*50)
    click.echo("STATISTIK")
    click.echo("="*50)
    
    click.echo(f"\n📊 Antal mätningar: {stats['total_readings']}")
    
    click.echo(f"\n⚡ Spänning:")
    click.echo(f"   Genomsnitt: {stats['avg_voltage']:.2f} V")
    click.echo(f"   Min:        {stats['min_voltage']:.2f} V")
    click.echo(f"   Max:        {stats['max_voltage']:.2f} V")
    
    click.echo(f"\n🌡️  Temperatur:")
    click.echo(f"   Genomsnitt: {stats['avg_temperature']:.2f} °C")
    click.echo(f"   Min:        {stats['min_temperature']:.2f} °C")
    click.echo(f"   Max:        {stats['max_temperature']:.2f} °C")
    
    click.echo(f"\n🔋 SoC:")
    click.echo(f"   Genomsnitt: {stats['avg_soc']:.2f} %")
    
    click.echo(f"\n🏥 SoH:")
    click.echo(f"   Genomsnitt: {stats['avg_soh']:.2f} %")
    
    click.echo("\n" + "="*50)

@cli.command()
@click.option('--count', default=100, help='Antal mätningar att generera')
def generate(count):
    """Generera demonstrationsdata"""
    
    click.echo(f"🔄 Genererar {count} telemetrimätningar...")
    
    generated = monitor.generate_demo_data(count)
    
    click.echo(f"✅ {generated} mätningar genererade och sparade i databasen")
    click.echo("\n💡 Tips: Kör 'battery-monitor status' för att se aktuell status")

@cli.command()
@click.option('--soc', type=float, prompt='SoC (%)', help='State of Charge')
@click.option('--soh', type=float, prompt='SoH (%)', help='State of Health')
def predict(soc, soh):
    """Förutsäg räckvidd baserat på SoC och SoH"""
    
    range_km = calculator.predict_remaining_range(soc, soh)
    
    click.echo(f"\n🛣️  RÄCKVIDDSFÖRUTSÄGELSE")
    click.echo(f"   SoC: {soc} %")
    click.echo(f"   SoH: {soh} %")
    click.echo(f"   Uppskattad räckvidd: {range_km} km")

@cli.command()
@click.option('--voltage', type=float, prompt='Spänning (V)', help='Batteriets spänning')
@click.option('--current', type=float, prompt='Ström (A)', help='Batteriets ström')
@click.option('--temperature', type=float, prompt='Temperatur (°C)', help='Batteriets temperatur')
def analyze(voltage, current, temperature):
    """Analysera batteriets hälsa från telemetridata"""
    
    # Beräkna SoH
    soh = calculator.calculate_soh(voltage, current, temperature)
    
    # Hämta hälsostatus
    health_status, description = calculator.get_health_status(soh)
    
    # Uppskatta ålder
    age = calculator.calculate_battery_age(voltage)
    
    # Uppskatta återstående cykler
    cycles = calculator.estimate_cycles_remaining(soh)
    
    click.echo("\n" + "="*50)
    click.echo("BATTERIANALYS")
    click.echo("="*50)
    
    click.echo(f"\n📊 Inmatad data:")
    click.echo(f"   Spänning:    {voltage} V")
    click.echo(f"   Ström:       {current} A")
    click.echo(f"   Temperatur:  {temperature} °C")
    
    click.echo(f"\n🔬 Beräknade värden:")
    click.echo(f"   SoH:         {soh} %")
    click.echo(f"   Ålder:       {age} %")
    click.echo(f"   Cykler kvar: {cycles} (ungefärligt)")
    
    click.echo(f"\n🏥 Hälsostatus: {health_status}")
    click.echo(f"   {description}")
    
    click.echo("\n" + "="*50)

@cli.command()
def clear():
    """Radera all data från databasen"""
    
    if click.confirm("⚠️  Är du säker på att du vill radera ALL data?"):
        db.clear_all_data()
        click.echo("✅ All data har raderats")
    else:
        click.echo("❌ Radering avbruten")

@cli.command()
def help():
    """Visa hjälp och kommandon"""
    
    click.echo("\n" + "="*50)
    click.echo("EV BATTERY MONITOR - HJÄLP")
    click.echo("="*50)
    
    click.echo("\n📋 Tillgängliga kommandon:")
    click.echo("\n  record       - Registrera en manuell mätning")
    click.echo("  status       - Visa aktuell batteriestatus")
    click.echo("  history      - Visa telemetrihistorik")
    click.echo("  statistics   - Visa statistik")
    click.echo("  generate     - Generera demonstrationsdata")
    click.echo("  predict      - Förutsäg räckvidd")
    click.echo("  analyze      - Analysera batteriets hälsa")
    click.echo("  clear        - Radera all data")
    click.echo("  help         - Visa denna hjälp")
    
    click.echo("\n💡 Exempel:")
    click.echo("  battery-monitor generate --count 50")
    click.echo("  battery-monitor status")
    click.echo("  battery-monitor history --limit 30")
    click.echo("  battery-monitor record")
    
    click.echo("\n" + "="*50)

if __name__ == '__main__':
    cli()
