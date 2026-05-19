EV Battery Monitor

En professionell CLI-applikation för övervakning och analys av elfordonsbatteriers hälsa.

Beskrivning

EV Battery Monitor är ett verktyg för att övervaka, analysera och förutsäga hälsan på elfordonsbatterier. 
Applikationen använder avancerade algoritmer för att beräkna State of Health (SoH) baserat på telemetridata och ger rekommendationer för optimal batterihantering.

Huvudfunktioner

- Telemetriövervakning: Registrera och lagra batteridata (spänning, ström, temperatur, SoC)
- SoH-beräkning: Avancerad regressionsmodell för att förutsäga batteriets hälsa
- Räckviddsförutsägelse: Beräkna återstående körsträcka baserat på SoC och SoH
- Hälsoanalys: Klassificera batteriets tillstånd och ge rekommendationer
- Historikanalys: Visa trender och statistik över tid
- Simulering: Generera realistisk testdata för demonstration

Installation

Förutsättningar

- Python 3.8 eller senare
- pip (Python pakethanterare)

Steg-för-steg installation

1. Klona eller ladda ner projektet
   ```bash
   cd ev-battery-monitor-cli
   ```

2. Installera beroenden
   ```bash
   pip install -r requirements.txt
   ```

3. Verifiera installation
   ```bash
   python src/main.py --help
   ```

Användning

Grundläggande kommandon

Registrera en mätning
```bash
python src/main.py record
```
Följ prompterna för att mata in:
- Spänning (V)
- Ström (A)
- Temperatur (°C)
- SoC (%)

Visa aktuell status
```bash
python src/main.py status
```
Visar:
- Aktuell telemetridata
- Beräknad SoH
- Batteriets hälsostatus
- Uppskattad räckvidd
- Rekommendationer

Visa telemetrihistorik
```bash
python src/main.py history --limit 30
```
Visar de senaste mätningarna i tabellformat.

Visa statistik
```bash
python src/main.py statistics
```
Visar genomsnitt, min och max för alla telemetriparametrar.

Generera demonstrationsdata
```bash
python src/main.py generate --count 100
```
Genererar realistisk testdata för att testa systemet.

Analysera batteriets hälsa
```bash
python src/main.py analyze
```
Detaljerad analys av batteriets tillstånd:
- State of Health (SoH)
- Uppskattad ålder
- Återstående cykler
- Hälsostatus

Förutsäga räckvidd
```bash
python src/main.py predict
```
Beräknar återstående körsträcka baserat på SoC och SoH.

Radera all data
```bash
python src/main.py clear
```
Raderar all lagrad data från databasen.

Arkitektur

Moduler

`database.py`
Hanterar all datapersistens med SQLite:
- `BatteryDatabase`: Huvudklass för databaskommunikation
- Tabeller: `battery_telemetry` och `battery_sessions`

`soh_calculator.py`
Implementerar SoH-beräkningsalgoritmer:
- `SoHCalculator`: Beräknar State of Health
- Regressionsmodell som tar hänsyn till:
  - Spänningsnedbrytning
  - Temperaturpåverkan
  - Strömbelastning
  - Laddningscykler

`battery_monitor.py`
Huvudövervakningsmotorn:
- `BatterySimulator`: Genererar realistisk testdata
- `BatteryMonitor`: Orkestrerar övervakning och analys

`cli.py`
Kommandoradsgränssnitt:
- Click-baserad CLI
- Användarvänlig interaktion
- Formaterad tabellutmatning

Databasschema

Battery_telemetry
```sql
- id: INTEGER PRIMARY KEY
- timestamp: DATETIME
- voltage: REAL (V)
- current: REAL (A)
- temperature: REAL (°C)
- soc: REAL (%)
- soh: REAL (%)
```

Battery_sessions
```sql
- id: INTEGER PRIMARY KEY
- session_type: TEXT ('charging' eller 'discharging')
- start_time: DATETIME
- end_time: DATETIME
- start_soc: REAL (%)
- end_soc: REAL (%)
- start_soh: REAL (%)
- end_soh: REAL (%)
- energy_consumed: REAL (kWh)
- avg_temperature: REAL (°C)
```

SoH-beräkningsalgoritm

State of Health (SoH) beräknas med en regressionsmodell som kombinerar flera faktorer:

Beräkningsformel

```
SoH = (V_ratio × 0.4 + V_degradation × 0.3 + T_factor × 0.2 + I_stress × 0.1) × 100
```

Där:
- V_ratio: Normaliserad spänning (aktuell/nominell)
- V_degradation: Spänningsnedbrytning över cykler
- T_factor: Temperaturpåverkan (optimal omkring 25°C)
- I_stress: Strömbelastningspåverkan

Batterihälsa (SoH)

90 - 100% : Utmärkt
Batteriet mår jättebra.

70 - 89% : Bra
Normalt slitage, inga problem.

50 - 69% : Dålig
Dags för service snart.

Under 50% : Kritisk
Byt ut batteriet direkt


Testning

Projektet innehåller omfattande tester för alla moduler.

Kör alla tester
```bash
python -m pytest tests/ -v
```

Testöversikt

- test_soh_calculator.py**: 21 tester för SoH-beräkningar
- test_database.py**: 12 tester för databaskommunikation
- test_battery_monitor.py**: 13 tester för övervakning och simulering

Total: 46 tester (alla passerar)

Exempel på användning

Scenario 1: Övervaka ett batteri

```bash
Generera testdata
python src/main.py generate --count 50

Visa aktuell status
python src/main.py status

Visa historik
python src/main.py history --limit 20

Visa statistik
python src/main.py statistics
```

Scenario 2: Registrera manuell mätning

```bash
python src/main.py record
- Mata in:
- Spänning: 395
- Ström: 75
- Temperatur: 28
- SoC: 85

Systemet beräknar automatiskt SoH och visar rekommendationer
```

Scenario 3: Analysera batteriets hälsa

```bash
python src/main.py analyze
Mata in samma data som ovan
Får detaljerad analys med ålder, cykler kvar, etc.
```

Filstruktur

Här är en överblick på projektets filer:

    src/ – Innehåller all källkod (main.py, cli.py, database.py, m.fl.)

    tests/ – Alla enhetstester för att kontrollera logiken.

    data/ – Här sparas databasfilen (battery.db).

    requirements.txt – Lista på bibliotek som behövs.

    README.md – Denna fil
```

Tekniska specifikationer

Beroenden

- click** (8.1.7): CLI-ramverk
- tabulate** (0.9.0): Tabellformatering
- pytest (7.4.3): Testramverk
- numpy (1.24.3): Numeriska beräkningar

Systemkrav

- Python 3.8+
- 50 MB diskutrymme (för databas och kod)
- Alla plattformar: Windows, macOS, Linux

Begränsningar och framtida utveckling

Nuvarande begränsningar

- Simulatorn genererar idealiserad data (inte verklig telemetri)
- SoH-modellen är baserad på förenklade antaganden
- Ingen stöd för flera batterier samtidigt
- Ingen grafisk visualisering

Möjliga förbättringar

- Integrera med verklig batteridata från fordon
- Implementera machine learning för bättre SoH-förutsägelse
- Stöd för flera batterier och flottor
- Grafisk dashboard
- REST API för integration
- Exportfunktionalitet (CSV, JSON)

Felsökning

Problem: "ModuleNotFoundError"
Lösning: Se till att alla beroenden är installerade:
```bash
pip install -r requirements.txt
```

Problem: "Permission denied" på database.db
Lösning: Kontrollera filrättigheter eller radera databasen:
```bash
rm data/battery.db
python src/main.py status
```

Problem: Tester misslyckas
Lösning: Se till att pytest är installerat:
```bash
pip install pytest pytest-cov
python -m pytest tests/ -v
```

