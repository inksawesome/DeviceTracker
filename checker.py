import json
import os
from scanner import scan_network
from notifier import send_email_alert
from logger import log_event

AUTH_DB = "auth_db.json"


def load_authorized_devices():
    if not os.path.isfile(AUTH_DB):
        return []

    with open(AUTH_DB, "r") as f:
        try:
            return json.load(f)
        except:
            return []


def normalize_mac(mac):
    return mac.strip().lower().replace("-", ":").replace(" ", "")


def get_device_name(mac, authorized_list):
    """Return device name if MAC is authorized."""
    for entry in authorized_list:
        if normalize_mac(entry.get("mac", "")) == mac:
            return entry.get("name", "Unknown Device")
    return None


def check_devices():
    
    print("\n🔎 Checking for unauthorized devices...")

    authorized_list = load_authorized_devices()
    
    # Extract authorized MACs
    authorized_macs = [
        normalize_mac(d["mac"])
        for d in authorized_list
        if "mac" in d
    ]
    
    # Extract authorized IPs (for devices like Hotspots that have variable MACs)
    authorized_ips = [
        d["ip"]
        for d in authorized_list
        if "ip" in d
    ]

    devices = scan_network()

    if not devices:
        print("⚠️ No devices detected.")
        return 
        

    for dev in devices:
        mac = normalize_mac(dev["mac"])

        # Check if authorized by IP first (useful for My-Hotspot with variable MAC)
        if dev["ip"] in authorized_ips:
            # Find the device name by IP
            device_name = next((d.get("name", "Unknown Device") for d in authorized_list if d.get("ip") == dev["ip"]), "Unknown Device")
            print(f"✅ Authorized (by IP): {device_name} — {dev['ip']} ({dev['mac']})")
            log_event(dev, "Authorized", note=f"Authorized by IP: {device_name}")
            continue

        device_name = get_device_name(mac, authorized_list)

        if mac in authorized_macs:
            # Show device name in output
            print(f"✅ Authorized: {device_name} — {dev['ip']} ({dev['mac']})")
            log_event(dev, "Authorized", note=f"Device name: {device_name}")

        else:
            print(f"🚨 Unauthorized device: {dev['ip']} ({dev['mac']})")

            sent = send_email_alert(dev)
            note = "Email alert sent" if sent else "Email failed"

            log_event(dev, "Unauthorized", note=note)


if __name__ == "__main__":
    check_devices()
