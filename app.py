from flask import Flask, render_template, render_template_string, request, redirect, jsonify
import sqlite3
import os
import math
import requests
import json

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), 'templates'))

# ---------- Database Setup ----------
def init_db():
    conn = sqlite3.connect("soldiers.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS soldiers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            soldier_name TEXT NOT NULL,
            soldier_id TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- Drone Functions ----------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon/2)**2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def generate_path(lat1, lon1, lat2, lon2, steps=20):
    return [(lat1+i*(lat2-lat1)/steps, lon1+i*(lon2-lon1)/steps) for i in range(steps+1)]

def get_weather(lat, lon, api_key):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        d = requests.get(url).json()
        return d["weather"][0]["main"], d["wind"]["speed"], d["main"]["temp"]
    except:
        return "Clear", 0, 25

# ---------- Routes ----------
@app.route("/")
def login():
    return render_template("login.html")

@app.route("/wallpaper")
def wallpaper():
    return render_template("../wallpaper.html")

@app.route("/frontpage")
def frontpage():
    return render_template_string(FRONT_PAGE_HTML)


# Inlined frontpage HTML to avoid external file dependency
FRONT_PAGE_HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>MedEvac Drone | Secure Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <!-- Google Font -->
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Inter', sans-serif;
        }

        body {
            min-height: 100vh;
            background: radial-gradient(circle at top, #0f1c2e, #060b17);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
        }

        /* Card */
        .login-card {
            width: 420px;
            padding: 40px 35px;
            background: linear-gradient(180deg, rgba(15,28,46,0.9), rgba(10,18,32,0.9));
            border-radius: 22px;
            box-shadow: 0 25px 60px rgba(0,0,0,0.6);
            text-align: center;
        }

        /* Logo */
        .logo {
            width: 90px;
            height: 90px;
            margin: 0 auto 20px;
            background: linear-gradient(135deg, #16c5ff, #1b74ff);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .logo svg {
            width: 44px;
            height: 44px;
            fill: #ffffff;
        }

        h1 {
            font-size: 28px;
            font-weight: 700;
            margin-bottom: 6px;
        }

        .subtitle {
            font-size: 14px;
            color: #9fb3c8;
            margin-bottom: 28px;
        }

        /* Security Badge */
        .security-box {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            background: rgba(22, 197, 255, 0.12);
            border: 1px solid rgba(22, 197, 255, 0.25);
            padding: 14px;
            border-radius: 14px;
            margin-bottom: 22px;
            color: #66e0ff;
            font-size: 14px;
            font-weight: 500;
        }

        /* Button */
        .login-btn {
            width: 100%;
            padding: 16px;
            border: none;
            border-radius: 16px;
            font-size: 18px;
            font-weight: 600;
            color: #ffffff;
            cursor: pointer;
            background: linear-gradient(135deg, #0ea5e9, #2563eb);
            box-shadow: 0 10px 25px rgba(37, 99, 235, 0.4);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }

        .login-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 15px 35px rgba(37, 99, 235, 0.55);
        }

        /* Info text */
        .info {
            margin-top: 18px;
            font-size: 12px;
            color: #7f93aa;
            line-height: 1.6;
        }

        /* Footer */
        .footer {
            margin-top: 30px;
            font-size: 12px;
            color: #5f738b;
        }

        .footer span {
            color: #00d1ff;
        }

        @media (max-width: 480px) {
            .login-card {
                width: 90%;
                padding: 30px 25px;
            }
        }
    </style>
</head>

<body>

<div class="login-card">

    <!-- Logo -->
    <div class="logo">
        <!-- Plane Icon -->
        <svg viewBox="0 0 24 24">
            <path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3-1 3 1v-1.5L13 19v-5.5l8 2.5z"/>
        </svg>
    </div>

    <h1>MedEvac Drone</h1>
    <div class="subtitle">Emergency Medical Supply Control System</div>

    <!-- Security -->
    <div class="security-box">
        🔒 Secure Authentication Required
    </div>

    <!-- Button -->
    <button class="login-btn">Secure Login</button>

    <!-- Info -->
    <div class="info">
        This system uses Internet Identity for secure, decentralized authentication
    </div>

    <!-- Footer -->
    <div class="footer">
        © 2025. Built by <span>TechTitans</span>
    </div>

</div>

</body>
</html>'''

@app.route("/authenticate", methods=["POST"])
def authenticate():
    # Here you can add real authentication later
    return redirect("/soldier")

@app.route("/soldier", methods=["GET", "POST"])
def soldier():
    if request.method == "POST":
        name = request.form["name"]
        soldier_id = request.form["soldier_id"]

        conn = sqlite3.connect("soldiers.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO soldiers (soldier_name, soldier_id) VALUES (?, ?)",
            (name, soldier_id)
        )
        conn.commit()
        conn.close()

        return render_template("success.html", name=name)

    return render_template("soldier.html")

@app.route("/drone")
def drone():
    return render_template("drone.html")

@app.route("/api/mission", methods=["POST"])
def mission():
    data = request.json
    base_lat = float(data.get("base_lat", 12.9716))
    base_lon = float(data.get("base_lon", 77.5946))
    emer_lat = float(data.get("emer_lat", 12.9352))
    emer_lon = float(data.get("emer_lon", 77.6245))
    speed = float(data.get("speed", 40))
    battery = float(data.get("battery", 100))
    payload = float(data.get("payload", 3))
    fleet = int(data.get("fleet", 2))
    api_key = data.get("api_key", "")

    weather, wind, temp = get_weather(emer_lat, emer_lon, api_key) if api_key else ("Clear", 0, 25)
    
    dist = haversine(base_lat, base_lon, emer_lat, emer_lon)
    adj_speed = speed - payload*0.5
    if weather=="Wind": adj_speed -= wind*0.5
    elif weather=="Rain": adj_speed -= 10
    elif weather=="Storm": adj_speed -= 15
    time_req = dist/max(adj_speed,10)*60

    path_out = generate_path(base_lat, base_lon, emer_lat, emer_lon)
    path_back = generate_path(emer_lat, emer_lon, base_lat, base_lon)
    full_path = path_out + path_back

    return jsonify({
        "distance": dist,
        "time_required": time_req,
        "weather": weather,
        "wind": wind,
        "temp": temp,
        "fleet": fleet,
        "battery": battery,
        "path": full_path
    })

if __name__ == "__main__":
    app.run(debug=True)
