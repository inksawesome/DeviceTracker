import csv
import os
from datetime import datetime
import threading

LOG_FILE = "events.csv"
_lock = threading.Lock()   # ensures thread-safe writes


def log_event(device, status, note=""):
    """
    Log a single event into events.csv.

    device: dict containing {
        "ip":  "...",
        "mac": "..."
    }
    status: "Authorized" or "Unauthorized"
    note:   Optional message (string)
    """

    # CSV Header
    header = ["Timestamp", "IP", "MAC", "Status", "Note"]

    # Row to write
    row = [
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        device.get("ip", ""),
        device.get("mac", ""),
        status,
        note
    ]

    # Thread-safe write operation
    with _lock:
        file_exists = os.path.isfile(LOG_FILE)

        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)

            # Write header only once
            if not file_exists:
                writer.writerow(header)

            writer.writerow(row)
