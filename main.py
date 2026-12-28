import ipaddress
import re
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "test_logs.txt"
DATABASE_FILE = BASE_DIR / "siem.db"
BRUTE_FORCE_THRESHOLD = 5

LOG_PATTERN = re.compile(
    r"^(?P<date>\S+)\s+(?P<machine>\S+)\s+"
    r"(?P<service>[\w-]+)\[(?P<pid>\d+)\]:\s*(?P<message>.*)$"
)
IP_PATTERN = re.compile(r"\bfrom\s+([0-9.]+)\b")


def create_tables(cursor):
    """Create the event and alert tables when they do not exist."""
    cursor.execute(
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
    cursor.execute(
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


def main():
    if not LOG_FILE.is_file():
        raise FileNotFoundError(f"Log file not found: {LOG_FILE}")

    connexion = sqlite3.connect(DATABASE_FILE)

    try:
        curseur = connexion.cursor()
        create_tables(curseur)

        tentatives = {}

        with LOG_FILE.open("r", encoding="utf-8") as fichier:
            for ligne in fichier:
                resultat = LOG_PATTERN.match(ligne.strip())
                if not resultat:
                    continue

                date = resultat.group("date")
                machine = resultat.group("machine")
                service = resultat.group("service")
                pid = resultat.group("pid")
                message = resultat.group("message")

                # Avoid inserting the same event again when the sample is reprocessed.
                curseur.execute(
                    """
                    SELECT 1 FROM evenements
                    WHERE machine = ? AND service = ? AND pid = ? AND message = ?
                    LIMIT 1
                    """,
                    (machine, service, pid, message),
                )

                if curseur.fetchone() is None:
                    curseur.execute(
                        """
                        INSERT INTO evenements
                        (date, machine, service, pid, message)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (date, machine, service, pid, message),
                    )

                if "Failed password" not in message:
                    continue

                resultat_ip = IP_PATTERN.search(message)
                if not resultat_ip:
                    continue

                ip = resultat_ip.group(1)
                try:
                    ip = str(ipaddress.ip_address(ip))
                except ValueError:
                    # Ignore malformed IP-like strings in log messages.
                    continue

                tentatives[ip] = tentatives.get(ip, 0) + 1

        for ip, compteur in tentatives.items():
            if compteur < BRUTE_FORCE_THRESHOLD:
                continue

            description = (
                f"{compteur} failed login attempts detected "
                f"(threshold: {BRUTE_FORCE_THRESHOLD})"
            )

            # Keep one stored brute-force alert per source IP in this prototype.
            curseur.execute(
                "SELECT 1 FROM alertes WHERE type = ? AND ip = ? LIMIT 1",
                ("Brute Force", ip),
            )

            if curseur.fetchone() is None:
                curseur.execute(
                    """
                    INSERT INTO alertes (date, type, ip, description)
                    VALUES (datetime('now'), ?, ?, ?)
                    """,
                    ("Brute Force", ip, description),
                )

        connexion.commit()

        curseur.execute("SELECT COUNT(*) FROM evenements")
        nombre_evenements = curseur.fetchone()[0]

        curseur.execute("SELECT COUNT(*) FROM alertes")
        nombre_alertes = curseur.fetchone()[0]

        print("Analysis completed.")
        print(f"Events stored: {nombre_evenements}")
        print(f"Alerts stored: {nombre_alertes}")

    finally:
        connexion.close()


if __name__ == "__main__":
    main()
