import subprocess
import re
import threading
import platform

# Set your base subnet here (ending with a dot)
BASE_DEFAULT = "10.91.115."   # Example: "192.168.1." or "10.0.0."


def _normalize_mac(mac):
    """Return MAC in lowercase colon-separated format."""
    mac = mac.lower().replace('-', ':')
    parts = mac.split(':')
    if len(parts) == 6:
        return ':'.join(p.zfill(2) for p in parts)
    return mac


def _ping_ip(ip):
    """Ping an IP once with a 50ms timeout to make it appear in ARP table."""
    try:
        subprocess.run(
            ["ping", "-n", "1", "-w", "50", ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except:
        pass


def _read_arp_table(base):
    """Parse Windows ARP table and return devices in the same subnet."""
    try:
        output = subprocess.check_output("arp -a", shell=True).decode(errors='ignore')
    except:
        return []

    pattern = r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-f\-]{17})"
    matches = re.findall(pattern, output, re.IGNORECASE)

    devices = []
    for ip, mac in matches:
        if ip.startswith(base):
            mac = _normalize_mac(mac)
            if mac != "ff:ff:ff:ff:ff:ff":    # Remove broadcast
                devices.append({"ip": ip, "mac": mac})

    return devices

def _get_local_device(base):
    """Attempt to get the local interface IP and MAC that match the base subnet."""
    try:
        output = subprocess.check_output("ipconfig /all", shell=True).decode(errors='ignore')
        for block in output.split("adapter"):
            ip_match = re.search(r"(?:IPv4 Address|IP Address)[^:]+:\s*([\d\.]+)", block)
            mac_match = re.search(r"Physical Address[^:]+:\s*([0-9A-Fa-f\-]{17})", block)
            if ip_match and mac_match:
                ip = ip_match.group(1)
                if ip.startswith(base):
                    return {"ip": ip, "mac": _normalize_mac(mac_match.group(1))}
    except:
        pass
    return None

# ------------------ Public API ------------------ #


def scan_network(target_base=None):
    """
    Scan the local network (Windows only).
    Returns: list of {"ip": "x.x.x.x", "mac": "xx:xx:xx:xx:xx:xx"}
    """
    base = target_base or BASE_DEFAULT

    if not platform.system().lower().startswith("win"):
        print("❌ This scanner.py is Windows-only.")
        return []

    print(f"🔍 Scanning network (Windows) on {base}0/24 ...")

    # Step 1: Ping sweep
    threads = []
    for i in range(1, 255):
        ip = f"{base}{i}"
        t = threading.Thread(target=_ping_ip, args=(ip,))
        t.daemon = True
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    # Step 2: Read ARP table
    devices = _read_arp_table(base)
    
    # Step 3: Add local machine interface
    local_dev = _get_local_device(base)
    if local_dev and local_dev["mac"] != "ff:ff:ff:ff:ff:ff" and not any(d["ip"] == local_dev["ip"] for d in devices):
        devices.append(local_dev)
        
    return devices


# Debug : Run directly
if __name__ == "__main__":
    devices = scan_network()
    print("\nConnected Devices:")
    for d in devices:
        print(f"{d['ip']}   {d['mac']}")
