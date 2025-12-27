from streamlit_js_eval import streamlit_js_eval
from geopy.geocoders import Nominatim
import requests

# -----------------------------------------------------
# NEW: SMART GET USER LOCATION (GPS + Fallback)
# -----------------------------------------------------
def get_user_location():
    """
    Returns (latitude, longitude) using:
    1. Browser GPS (navigator.geolocation)
    2. Fallback → IP-based geolocation via ipinfo.io
    3. Final fallback → Default location
    """

    # -----------------------------
    # Try Browser GPS first
    # -----------------------------
    coords = streamlit_js_eval(
        js_expressions="""
        new Promise((resolve) => {
            if (!navigator.geolocation) {
                resolve({error: "Geolocation unavailable"});
                return;
            }

            navigator.geolocation.getCurrentPosition(
                (pos) => resolve({
                    latitude: pos.coords.latitude,
                    longitude: pos.coords.longitude
                }),
                (err) => resolve({error: err.message})
            );
        });
        """,
        key="browser_gps"
    )

    if coords and "latitude" in coords and "longitude" in coords:
        return coords["latitude"], coords["longitude"]

    # -----------------------------
    # Fallback #1 → IP-based
    # -----------------------------
    try:
        ipinfo = requests.get("https://ipinfo.io/json", timeout=4).json()
        if "loc" in ipinfo:
            lat, lon = map(float, ipinfo["loc"].split(","))
            return lat, lon
    except:
        pass

    # -----------------------------
    # Fallback #2 → Default location
    # (Delhi, India — you can change this)
    # -----------------------------
    return 28.6139, 77.2090  # Default fallback (never returns None)


# -----------------------------------------------------
# Reverse Geocoding
# -----------------------------------------------------
def get_address_from_coordinates(lat, lon):
    try:
        geo = Nominatim(user_agent="ecoVisionAI")
        loc = geo.reverse((lat, lon), language="en")
        return loc.address if loc else "Unknown Location"
    except:
        return "Unknown Location"
