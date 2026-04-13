from flask import Flask, render_template_string
import json
import os

EVENTS_FILE = "events.csv"
AUTH_DB = "auth_db.json"

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>IoT Device Tracker Dashboard</title>
    <style>
        body { font-family: Arial; background: #f2f2f2; padding: 20px; }
        h1 { text-align: center; }
        table { width: 100%; border-collapse: collapse; background: white; }
        th, td { padding: 10px; border: 1px solid #ddd; text-align: left; }
        th { background: #4CAF50; color: white; }
        .authorized { color: green; font-weight: bold; }
        .unauthorized { color: red; font-weight: bold; }
    </style>
</head>
<body>
    <h1>IoT Device Tracker Dashboard</h1>

    <h2>Authorized Devices</h2>
    <table>
        <tr><th>Name</th><th>MAC</th></tr>
        {% for d in auth %}
        <tr>
            <td>{{ d.name }}</td>
            <td>{{ d.mac }}</td>
        </tr>
        {% endfor %}
    </table>

    <h2>Event Log</h2>
    <table>
        <tr>
            <th>Timestamp</th>
            <th>IP</th>
            <th>MAC</th>
            <th>Status</th>
            <th>Note</th>
        </tr>
        {% for e in events %}
        <tr>
            <td>{{ e[0] }}</td>
            <td>{{ e[1] }}</td>
            <td>{{ e[2] }}</td>
            <td class="{{ e[3]|lower }}">{{ e[3] }}</td>
            <td>{{ e[4] }}</td>
        </tr>
        {% endfor %}
    </table>

</body>
</html>
"""

def load_auth():
    if os.path.isfile(AUTH_DB):
        with open(AUTH_DB) as f:
            return json.load(f)
    return []

def load_events():
    if not os.path.isfile(EVENTS_FILE):
        return []
    rows = []
    with open(EVENTS_FILE) as f:
        for line in f.readlines()[1:]:
            parts = line.strip().split(",")
            rows.append(parts)
    return rows


@app.route("/")
def home():
    return render_template_string(HTML, auth=load_auth(), events=load_events())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
