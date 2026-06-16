import os
import csv
import json
import psutil
import platform
from datetime import datetime

# --- Load configuration ---
config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
try:
    with open(config_path) as config_file:
        config = json.load(config_file)
except (OSError, json.JSONDecodeError) as e:
    print(f"Warning: Could not load config.json ({e}). Using defaults.")
    config = {}

cpu_threshold = config.get("cpu_threshold", 90)
disk_threshold = config.get("disk_threshold", 80)
memory_threshold_bytes = config.get("memory_threshold_gb", 2) * (1024 ** 3)

# --- Collect metrics (cross-platform disk path) ---
try:
    cpu_percent = psutil.cpu_percent(interval=1)
    memory_available = psutil.virtual_memory().available
    disk_path = os.path.abspath(os.sep)  # "/" on Linux/Mac, "C:\" on Windows
    disk_percent = psutil.disk_usage(disk_path).percent
    boot_time = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
except Exception as e:
    print(f"Error collecting system metrics: {e}")
    raise SystemExit(1)

server_name = platform.node()
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
memory_available_gb = memory_available / (1024 ** 3)

# --- Evaluate status with WARNING tier ---
status = "HEALTHY"
warnings = []

if cpu_percent > cpu_threshold:
    status = "CRITICAL"
    warnings.append("High CPU usage detected!")
elif cpu_percent > cpu_threshold * 0.85:
    if status != "CRITICAL":
        status = "WARNING"
    warnings.append("Elevated CPU usage detected.")

if memory_available < memory_threshold_bytes:
    status = "CRITICAL"
    warnings.append("Low available memory detected!")
elif memory_available < memory_threshold_bytes * 2:
    if status != "CRITICAL":
        status = "WARNING"
    warnings.append("Memory availability is getting low.")

if disk_percent > disk_threshold:
    status = "CRITICAL"
    warnings.append("High disk usage detected!")
elif disk_percent > disk_threshold * 0.875:
    if status != "CRITICAL":
        status = "WARNING"
    warnings.append("Disk usage is elevated.")

# --- Build report lines once, reuse for console and file ---
def build_report_lines(status, warnings):
    lines = [
        "",
        "SERVER HEALTH REPORT",
        "====================",
        f"Server Name: {server_name}",
        f"Current Time: {current_time}",
        f"CPU Usage: {cpu_percent}%",
        f"Available Memory: {memory_available_gb:.2f} GB",
        f"Disk Usage: {disk_percent}%",
        f"Last Boot Time: {boot_time}",
        f"",
        f"Overall Status: {status}",
    ]
    if warnings:
        lines.append("")
        lines.append("Warnings:")
        for warning in warnings:
            lines.append(f"- {warning}")
    else:
        lines.append("")
        lines.append("No warnings detected. Server health is good.")
    return lines

report_lines = build_report_lines(status, warnings)

# --- Print to console ---
for line in report_lines:
    print(line)

# --- Write timestamped report file ---
base_dir = os.path.dirname(os.path.abspath(__file__))
reports_dir = os.path.join(base_dir, "reports")
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
report_filename = os.path.join(reports_dir, f"server_health_report_{timestamp}.txt")

try:
    os.makedirs(reports_dir, exist_ok=True)
    with open(report_filename, "w") as report_file:
        report_file.write("\n".join(report_lines) + "\n")
    print(f"\nReport saved to: {report_filename}")
except OSError as e:
    print(f"Warning: Could not write report file: {e}")

# --- Append row to CSV health log (creates file + header if new) ---
csv_path = os.path.join(reports_dir, "health_log.csv")
csv_headers = ["timestamp", "server_name", "cpu_percent", "memory_available_gb", "disk_percent", "status", "warnings"]

try:
    os.makedirs(reports_dir, exist_ok=True)
    file_exists = os.path.isfile(csv_path)
    with open(csv_path, "a", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=csv_headers)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "timestamp": current_time,
            "server_name": server_name,
            "cpu_percent": cpu_percent,
            "memory_available_gb": round(memory_available_gb, 2),
            "disk_percent": disk_percent,
            "status": status,
            "warnings": " | ".join(warnings) if warnings else "",
        })
    print(f"Health data appended to: {csv_path}")
except OSError as e:
    print(f"Warning: Could not write CSV log: {e}")