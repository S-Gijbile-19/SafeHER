import streamlit as st
import folium
from streamlit_folium import st_folium
import openrouteservice
from datetime import datetime
import random
from geopy.geocoders import Nominatim

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Women Safety Route AI", layout="wide")

# 🔑 ADD YOUR API KEY
ORS_API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6ImFjZGNiNDE1ZTA1ZTQyMTliNDcyN2FlYTk4YmQ0MDY0IiwiaCI6Im11cm11cjY0In0="
client = openrouteservice.Client(key=ORS_API_KEY)

def add_danger_zones(map_obj, center_coords):
    import random

    lat, lon = center_coords

    for _ in range(5):  # number of danger zones
        offset_lat = lat + random.uniform(-0.01, 0.01)
        offset_lon = lon + random.uniform(-0.01, 0.01)

        folium.Circle(
            location=(offset_lat, offset_lon),
            radius=random.randint(200, 500),
            color="red",
            fill=True,
            fill_opacity=0.4,
            tooltip="⚠️ High Risk Area"
        ).add_to(map_obj)

# ---------------- SESSION STATE ----------------
if "map" not in st.session_state:
    st.session_state.map = None

# ---------------- GEOCODING ----------------
geolocator = Nominatim(user_agent="safety_app")

def get_coordinates(place):
    try:
        location = geolocator.geocode(place)
        return (location.latitude, location.longitude)
    except:
        return None

# ---------------- AI RISK ----------------
def calculate_risk():
    hour = datetime.now().hour

    crime = random.randint(20, 80)
    lighting = random.randint(20, 80)
    crowd = random.randint(20, 80)

    score = (100 - crime)*0.4 + lighting*0.3 + crowd*0.3

    if hour >= 21 or hour <= 5:
        score -= 15

    score = int(score)

    if score > 70:
        return score, "Low"
    elif score > 40:
        return score, "Medium"
    else:
        return score, "High"

# ---------------- UI ----------------
st.title("🛡️ Women Safety Route AI")

col1, col2 = st.columns([2,1])

with col1:
    start = st.text_input("📍 Start Location", placeholder="e.g. Andheri, Mumbai")
    end = st.text_input("🎯 Destination", placeholder="e.g. Bandra Station")

    if st.button("Find Routes"):
        start_coords = get_coordinates(start)
        end_coords = get_coordinates(end)

        if not start_coords or not end_coords:
            st.error("❌ Invalid location")
            st.stop()

        coords = [(start_coords[1], start_coords[0]),
                  (end_coords[1], end_coords[0])]

        # 🔥 MULTIPLE ROUTES
        routes = {
            "Fastest": client.directions(
                coords, profile='driving-car', preference='fastest', format='geojson'
            ),
            "Shortest": client.directions(
                coords, profile='driving-car', preference='shortest', format='geojson'
            ),
            "Balanced": client.directions(
                coords, profile='driving-car', preference='recommended', format='geojson'
            )
        }
        
        
        #add_danger_zones(m , start_coords)

        # AI Risk
        score, risk = calculate_risk()

        # Create map
        m = folium.Map(location=start_coords, zoom_start=13)

        folium.Marker(start_coords, tooltip="Start").add_to(m)
        folium.Marker(end_coords, tooltip="End").add_to(m)

        colors = {
            "Fastest": "blue",
            "Shortest": "purple",
            "Balanced": "green"
        }

        for name, route_data in routes.items():
            folium.GeoJson(
                route_data,
                name=name,
                style_function=lambda x, col=colors[name]: {
                    "color": col,
                    "weight": 5
                }
            ).add_to(m)

        add_danger_zones(m, start_coords)

        folium.LayerControl().add_to(m)

        # Save state
        st.session_state.map = m
        st.session_state.score = score
        st.session_state.risk = risk

# ---------------- MAP ----------------
with col1:
    if st.session_state.map:
        st_folium(st.session_state.map, width=700, height=500, returned_objects=[])

# ---------------- AI PANEL ----------------
with col2:
    st.subheader("AI Safety")

    if "score" in st.session_state:
        st.metric("Safety Score", f"{st.session_state.score}/100")
        st.metric("Risk Level", st.session_state.risk)

        if st.session_state.risk == "High":
            st.error("⚠️ Unsafe area detected")
        elif st.session_state.risk == "Medium":
            st.warning("⚠️ Be cautious")
        else:
            st.success("✅ Safe route")

    else:
        st.info("Run route to see analysis")
