# Server Health Dashboard

A lightweight Python tool that collects real-time server metrics, evaluates health status, writes timestamped text reports, appends to a running CSV log, and generates an HTML dashboard with trend charts.

## Project Structure

```
server-health-dashboard/
│
├── app.py              # original v1 (kept for reference)
├── app_v2.py           # current version — collects metrics, writes report + CSV row
├── dashboard.py        # reads CSV, builds HTML dashboard
├── config.json         # configurable alert thresholds
├── requirements.txt    # pip dependencies
├── README.md
└── reports/
    ├── health_log.csv                    # cumulative health log (appended each run)
    ├── dashboard.html                    # generated dashboard (open in browser)
    └── server_health_report_*.txt        # per-run text snapshots
```

## Setup

```bash
pip install -r requirements.txt
```

## Usage

**Collect a health snapshot:**
```bash
python app_v2.py
```
Outputs a report to the console, saves a timestamped `.txt` to `reports/`, and appends a row to `reports/health_log.csv`.

**Open the dashboard:**
```bash
python dashboard.py
```
Reads `health_log.csv` and generates `reports/dashboard.html`, then opens it in your default browser.

## Configuration

Edit `config.json` to adjust alert thresholds without touching any Python code:

```json
{
  "cpu_threshold": 90,
  "disk_threshold": 80,
  "memory_threshold_gb": 2
}
```

| Key | Description | Default |
|---|---|---|
| `cpu_threshold` | CPU % that triggers CRITICAL | 90 |
| `disk_threshold` | Disk % that triggers CRITICAL | 80 |
| `memory_threshold_gb` | Available memory (GB) below which CRITICAL is set | 2 |

A WARNING is raised at 85% of the CPU threshold, 87.5% of the disk threshold, and 2× the memory threshold.

## Health Status

| Status | Meaning |
|---|---|
| HEALTHY | All metrics within normal range |
| WARNING | One or more metrics approaching threshold |
| CRITICAL | One or more metrics have exceeded threshold |

## Automating Collection

**Windows — Task Scheduler:**
Create a basic task that runs `python <full-path>\app.py` on your desired schedule (e.g. every 15 minutes).

**Linux/Mac — cron:**
```cron
*/15 * * * * /usr/bin/python3 /path/to/app.py
```

## Dashboard Charts

The HTML dashboard (no extra dependencies — uses Chart.js from CDN) shows:
- Summary cards with the latest snapshot values
- CPU, memory, and disk trend lines over time
- Health status distribution doughnut chart
