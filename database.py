import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent / "siem.db"

# Standalone demo script: creates the tables and inserts one synthetic event
# and one synthetic alert. The main.py pipeline also creates the tables.
with sqlite3.connect(DATABASE_FILE) as connexion:
    curseur = connexion.cursor()

    curseur.execute(
        """
        CREATE TABLE IF NOT EXISTS evenements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            machine TEXT,
            service TEXT,
            pid TEXT,
            message TEXT
        )
        """
    )

    curseur.execute(
        """
        CREATE TABLE IF NOT EXISTS alertes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            type TEXT,
            ip TEXT,
            description TEXT
        )
        """
    )

    curseur.execute(
        """
        INSERT INTO evenements (date, machine, service, pid, message)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            "2026-11-11T10:00:00+00:00",
            "lab-server",
            "sshd",
            "1001",
            "Failed password for admin from 192.168.1.10",
        ),
    )

    curseur.execute(
        """
        INSERT INTO alertes (date, type, ip, description)
        VALUES (?, ?, ?, ?)
        """,
        (
            "2026-11-11",
            "Brute Force",
            "192.168.1.10",
            "5 failed login attempts detected (synthetic sample)",
        ),
    )
