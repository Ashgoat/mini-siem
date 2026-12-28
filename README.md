# Mini-SIEM — Linux Authentication Log Monitor

A small educational SIEM prototype built with Python. It parses Linux-style authentication logs, counts failed SSH login attempts by source IP, stores events and alerts in SQLite, and displays the results in a Streamlit dashboard.

> **Project scope:** learning prototype, not a production SIEM. The current pipeline analyses a local sample log file; it does not continuously monitor a live system.

## Features

- Parse log entries containing a timestamp, hostname, service, PID and message.
- Store parsed events in a local SQLite database.
- Detect repeated `Failed password` messages and group attempts by source IP.
- Generate a brute-force alert when an IP reaches the configurable threshold (5 attempts by default).
- Display event and alert tables, summary metrics and charts in Streamlit.
- Unit tests for the brute-force detection functions.

## Data flow

`test_logs.txt` → `main.py` (parsing and detection) → `siem.db` (SQLite) → `app.py` (Streamlit dashboard)

## Tech stack

- Python 3
- SQLite
- Regular expressions
- Streamlit
- pandas
- unittest

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/Ashgoat/mini-siem.git
cd mini-siem
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the log analysis

```bash
python main.py
```

The script reads `test_logs.txt`, creates the SQLite tables when needed, and writes the parsed events and generated alerts to `siem.db`.

### 5. Open the dashboard

```bash
streamlit run app.py
```

### 6. Run the tests

```bash
python -m unittest discover -v
```

## Input log format

The sample file uses one entry per line in this format:

```text
TIMESTAMP HOSTNAME SERVICE[PID]: MESSAGE
```

To analyse another file, replace the sample data in `test_logs.txt` or change the `LOG_FILE` setting in `main.py`. The parser currently expects this log structure.

## Detection logic

The current rule counts messages containing `Failed password` for each valid IP address. When the number of failed attempts reaches `BRUTE_FORCE_THRESHOLD` (5 by default), the script records a `Brute Force` alert.

This is a simple demonstration rule. It does not apply a time window, correlate multiple log sources, enrich IP addresses, or prevent attacks.

## Repository structure

| File | Purpose |
|---|---|
| `main.py` | Parses the sample log, stores events and creates alerts |
| `detection.py` | Reusable functions for counting attempts and detecting brute force |
| `database.py` | Standalone database demonstration and sample data insertion |
| `app.py` | Streamlit dashboard |
| `test_logs.txt` | Synthetic sample authentication logs |
| `tests_jour9.py`, `test_detection.py` | Unit tests for detection logic |
| `requirements.txt` | Python dependencies |

## Limitations and next steps

- The project reads a local file rather than monitoring `/var/log/auth.log` continuously.
- Detection uses a fixed attempt threshold and does not yet consider a time window.
- The parser supports the sample log structure; other formats may need an adapted parser.
- Future improvements could include configurable input paths, time-window correlation, richer detection rules and additional tests.

## Disclaimer

This project is for educational and portfolio purposes. It is not intended to replace an enterprise SIEM or to be used as a production security monitoring system.
