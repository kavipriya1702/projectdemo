import streamlit as st
import pydeck as pdk
import math, time, pandas as pd, requests, random

# ------------------ BASIC FUNCTIONS ------------------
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
    url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    d = requests.get(url).json()
    return d["weather"][0]["main"], d["wind"]["speed"], d["main"]["temp"]

# ------------------ STREAMLIT UI ------------------
st.set_page_config(
    page_title="Emergency Medical Drone",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme styling
st.markdown("""
    <style>
    body {
        background: radial-gradient(circle at top, #0f1c2e, #060b17);
    }
    .stTitle {
        color: #ffffff !important;
    }
    .stMarkdown {
        color: #ffffff !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #16c5ff, #1b74ff);
        color: #ffffff;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #1b74ff, #16c5ff);
    }
    .stSlider {
        color: #ffffff !important;
    }
    .stNumberInput input {
        background: rgba(15, 28, 46, 0.9) !important;
        color: #ffffff !important;
        border: 1px solid rgba(22, 197, 255, 0.25) !important;
    }
    .stTextInput input {
        background: rgba(15, 28, 46, 0.9) !important;
        color: #ffffff !important;
        border: 1px solid rgba(22, 197, 255, 0.25) !important;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🚁 Emergency Medical Delivery Drone System")
st.caption("Professional Simulation | Fleet Management | Live Weather | Analytics")

st.sidebar.header("📍 Location Inputs")
base_lat = st.sidebar.number_input("Base Latitude", value=12.9716, format="%.6f")
base_lon = st.sidebar.number_input("Base Longitude", value=77.5946, format="%.6f")
emer_lat = st.sidebar.number_input("Emergency Latitude", value=12.9352, format="%.6f")
emer_lon = st.sidebar.number_input("Emergency Longitude", value=77.6245, format="%.6f")

speed   = st.sidebar.slider("🚀 Drone Speed (km/h)", 20, 80, 40)
battery = st.sidebar.slider("🔋 Battery (%)", 30, 100, 100)
payload = st.sidebar.slider("📦 Payload Weight (kg)", 1, 10, 3)
fleet   = st.sidebar.slider("🛩️ Number of Drones", 1, 5, 2)
API_KEY = st.sidebar.text_input("🔑 OpenWeatherMap API Key", type="password")

if st.button("🚨 Start Emergency Mission"):
    st.subheader("📊 Mission Details")
    try: weather, wind, temp = get_weather(emer_lat, emer_lon, API_KEY) if API_KEY else ("Clear",0,25)
    except: weather, wind, temp = "Clear",0,25

    dist = haversine(base_lat, base_lon, emer_lat, emer_lon)
    adj_speed = speed - payload*0.5
    if weather=="Wind": adj_speed -= wind*0.5
    elif weather=="Rain": adj_speed -= 10
    elif weather=="Storm": adj_speed -= 15
    time_req = dist/max(adj_speed,10)*60

    st.write(f"📏 Distance: {dist:.2f} km | ⏱️ ETA: {time_req:.2f} min")
    st.write(f"🌦️ {weather} | 💨 {wind} m/s | 🌡️ {temp} °C")
    st.write(f"🛩️ Fleet Size: {fleet}")
    drone_id = random.randint(1,fleet); st.info(f"✅ Drone #{drone_id} assigned")

    path_out  = generate_path(base_lat, base_lon, emer_lat, emer_lon)
    path_back = generate_path(emer_lat, emer_lon, base_lat, base_lon)
    full_path = path_out + path_back

    # Reserve 20% battery, spread drain across steps
    reserve = 20
    usable_battery = battery - reserve
    drain_per_step = usable_battery / len(full_path)

    status, map_container, progress = st.empty(), st.empty(), st.progress(0)
    route_df = pd.DataFrame(full_path, columns=["lat","lon"])
    route_layer = pdk.Layer("PathLayer", data=route_df, get_path="[['lon','lat']]", get_color=[0,0,255], width_scale=2, get_width=5)
    markers = pd.DataFrame([{"lat":base_lat,"lon":base_lon,"name":"Base"},{"lat":emer_lat,"lon":emer_lon,"name":"Emergency"}])
    marker_layer = pdk.Layer("ScatterplotLayer", data=markers, get_position="[lon,lat]", get_radius=200, get_fill_color=[0,255,0])

    for i,(lat,lon) in enumerate(full_path):
        if battery <= reserve: status.error("❌ Battery critically low. Mission aborted."); break
        if weather=="Storm" and random.random()<0.05: status.error("⚠️ GPS lost. Mission aborted."); break

        df = pd.DataFrame({"lat":[lat],"lon":[lon]})
        layer = pdk.Layer("ScatterplotLayer", data=df, get_position="[lon,lat]", get_radius=120, get_fill_color=[255,0,0])
        view = pdk.ViewState(latitude=lat, longitude=lon, zoom=13, pitch=45)
        r = pdk.Deck(layers=[layer,route_layer,marker_layer], initial_view_state=view)
        map_container.pydeck_chart(r)

        status.info(f"➡️ Drone moving... Step {i+1}/{len(full_path)} | 🔋 Battery: {battery:.1f}% | Weather: {weather}")
        progress.progress((i+1)/len(full_path))

        battery -= drain_per_step
        time.sleep(0.3)

    if battery > reserve:
        status.success("🏠 Mission complete! Drone returned safely.")
        status.success(f"🔋 Final Battery: {battery:.1f}% (Reserve maintained)")
    else:
        status.warning("⚠️ Drone barely made it back with minimum reserve.")



















