import psutil
import platform
from datetime import datetime

cpu_percent = psutil.cpu_percent(interval=1)
memory_info = psutil.virtual_memory().available
disk_percent = psutil.disk_usage("C:\\").percent
boot_time = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
server_name = platform.node()
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

"""print("SERVER HEALTH REPORT")
print("====================")
print(f"Server Name: {server_name}")
print(f"Current Time: {current_time}")
print(f"CPU Usage: {cpu_percent}%")
print(f"Available Memory: {memory_info / (1024 ** 3):.2f} GB")
print(f"Disk Usage: {disk_percent}%")
print(f"Last Boot Time: {boot_time}")"""


"""if cpu_percent > 80 or memory_info < 2 * (1024 ** 3) or disk_percent > 90:
    print("\nWARNING: Server health is critical!")
else:
    print("\nServer health is good.")"""
    
if cpu_percent > 90:
    print("\nWARNING: High CPU usage detected!")
elif memory_info < 2 * (1024 ** 3):  # Less than 2 GB available
    print("\nWARNING: Low available memory detected!")
elif disk_percent > 80:
    print("\nWARNING: High disk usage detected!")
else:
    print("\nServer health is good.")