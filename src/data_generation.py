import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Number of rows (minutes)
num_rows = 10000

# Create timestamps
start_time = datetime.now()
timestamps = [start_time + timedelta(minutes=i) for i in range(num_rows)]

# Generate normal load
cpu_usage = np.random.normal(loc=50, scale=10, size=num_rows)
memory_usage = np.random.normal(loc=60, scale=10, size=num_rows)
active_connections = np.random.normal(loc=200, scale=50, size=num_rows)
query_latency = np.random.normal(loc=100, scale=20, size=num_rows)
disk_read = np.random.normal(loc=100, scale=30, size=num_rows)
disk_write = np.random.normal(loc=80, scale=25, size=num_rows)
deadlock_count = np.random.poisson(lam=1, size=num_rows)
lock_wait_time = np.random.normal(loc=5, scale=2, size=num_rows)

# Introduce peak event
for i in range(2000, 2500):
    cpu_usage[i] += 20
    memory_usage[i] += 15
    active_connections[i] += 200
    query_latency[i] += 50
    disk_read[i] += 70
    disk_write[i] += 60
    deadlock_count[i] += 2
    lock_wait_time[i] += 5

incident = np.zeros(num_rows)
crash_points = [2400, 5000, 7500]

for point in crash_points:
    for i in range(point - 20, point):
        idx = i - (point - 20)

        cpu_usage[i] += np.linspace(10, 50, 20)[idx]
        memory_usage[i] += np.linspace(10, 40, 20)[idx]
        active_connections[i] += np.linspace(100, 600, 20)[idx]
        query_latency[i] += np.linspace(20, 200, 20)[idx]
        disk_read[i] += np.linspace(50, 200, 20)[idx]
        disk_write[i] += np.linspace(40, 180, 20)[idx]
        deadlock_count[i] += 2
        lock_wait_time[i] += np.linspace(5, 25, 20)[idx]

    for i in range(point - 10, point):
        incident[i] = 1

# Clip values
cpu_usage = np.clip(cpu_usage, 0, 100)
memory_usage = np.clip(memory_usage, 0, 100)
active_connections = np.clip(active_connections, 0, None)
query_latency = np.clip(query_latency, 0, None)
disk_read = np.clip(disk_read, 0, None)
disk_write = np.clip(disk_write, 0, None)
lock_wait_time = np.clip(lock_wait_time, 0, None)

data = pd.DataFrame({
    "timestamp": timestamps,
    "cpu_usage": cpu_usage,
    "memory_usage": memory_usage,
    "active_connections": active_connections,
    "query_latency": query_latency,
    "disk_read": disk_read,
    "disk_write": disk_write,
    "deadlock_count": deadlock_count,
    "lock_wait_time": lock_wait_time,
    "incident": incident
})

# ✅ FIXED PATH
data.to_csv("data/db_guardian_dataset.csv", index=False)

print("Dataset generated successfully!")
print("Total incident rows:", int(data["incident"].sum()))
