import pydeck as pdk
import streamlit as st

# Sample Live EOS-1 Coordinates (Latitude, Longitude, Altitude)
sat_lat = 17.3850
sat_lon = 78.4867
sat_alt = 400000  # 400 km LEO Orbit Height

st.markdown("### 🛰️ EOS-1 Real-Time 3D Orbital Track")

# Create 3D Globe / Map Deck
view_state = pdk.ViewState(
    latitude=sat_lat,
    longitude=sat_lon,
    zoom=3,
    pitch=45,
)

layer = pdk.Layer(
    "ScatterplotLayer",
    data=[{"lat": sat_lat, "lon": sat_lon, "radius": 150000}],
    get_position="[lon, lat]",
    get_color="[0, 255, 150, 200]",  # Glowing Green Marker
    get_radius="radius",
    pickable=True,
)

st.pydeck_chart(pdk.Deck(
    map_style="mapbox://styles/mapbox/dark-v10",
    initial_view_state=view_state,
    layers=[layer],
    tooltip={"text": "EOS-1 Satellite | Altitude: 400 km"}
))