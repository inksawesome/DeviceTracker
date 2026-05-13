# IoT Device Tracker

A modular network security system for Windows designed to monitor your local network, detect unauthorized IoT devices, and alert you in real-time.

## Features
- **Network Scanning**: Continuously scans your local network using ping sweeps and ARP tables to discover connected devices.
- **Device Authorization**: Maintains a whitelist of authorized devices (MAC and IP addresses) in a local JSON database (`auth_db.json`).
- **Alerts & Notifications**: Sends an immediate email notification via SMTP if an unrecognized device connects to the network.
- **Event Logging**: Records all network events (authorized and unauthorized devices) to a CSV log file (`events.csv`) in a thread-safe manner.
- **Dashboard**: A simple Flask web dashboard to view authorized devices and monitor network events via an easy-to-read table.

## Architecture
The system consists of several decoupled modules:
- **`scanner.py`**: Discovers devices on the local network (Windows only) by executing parallel ping sweeps and parsing the ARP table.
- **`checker.py`**: The core engine that orchestrates the flow. It cross-references scanned devices with the authorized list in `auth_db.json`.
- **`logger.py`**: Logs device access statuses (Authorized/Unauthorized) along with timestamps to `events.csv`.
- **`notifier.py`**: Sends email alerts using a pre-configured SMTP server when unauthorized devices are detected.
- **`dashboard.py`**: A Flask web application that serves a UI reading from `auth_db.json` and `events.csv` to provide a visual summary of network activity.

## Prerequisites
- **Operating System**: Windows (Required for `arp -a` and `ipconfig` parsing logic in `scanner.py`)
- **Python**: Version 3.6 or higher
- **Packages**: Flask (`pip install Flask`)

## Setup & Configuration

1. **Install Requirements**:
   ```cmd
   pip install Flask
   ```

2. **Configure the Network Subnet**:
   - Open `scanner.py` and update the `BASE_DEFAULT` variable to match your local network subnet (e.g., `"192.168.1."`, `"10.0.0."`, or `"10.91.115."`). Note that it must end with a dot.

3. **Configure Email Notifications**:
   - Open `notifier.py` and update `sender`, `password`, and `receiver` with your email credentials.
   - *Note: If using Gmail, you need to use an "App Password" rather than your standard account password.*

4. **Set Authorized Devices**:
   - Edit `auth_db.json` and add your known devices. You can authorize devices by MAC address or IP address (useful for hotspots with randomized MACs).
   - Format example:
     ```json
     [
       {"name": "My Windows Laptop", "mac": "aa:bb:cc:dd:ee:ff"},
       {"name": "Smart TV", "ip": "192.168.1.5"}
     ]
     ```

## Usage

**1. Running the Security Checker**:
Execute `checker.py` to perform a network scan, validate devices, log events, and send alerts if necessary. You can set this up as a scheduled task to run periodically.
```cmd
python checker.py
```

**2. Viewing the Dashboard**:
Start the Flask server to view the web dashboard.
```cmd
python dashboard.py
```
Open your web browser and navigate to `http://localhost:5000`.

## Security Note
Make sure not to commit `notifier.py` with your real email passwords to public version control, or use environment variables to load sensitive credentials.
