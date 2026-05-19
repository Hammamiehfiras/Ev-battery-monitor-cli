#!/usr/bin/env python3
"""
EV Battery Monitor - Huvudprogram
Startpunkt för CLI-applikationen
"""

import sys
import os

# Lägg till src-katalog i Python-sökvägen
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli import cli

if __name__ == '__main__':
    cli()
