import json
import requests
from math import radians, sin, cos, sqrt, atan2
from pathlib import Path

FACILITY_FILE = Path("facilities.json")

# Map YOLO class name → index
# MUST MATCH your dataset EXACTLY
CLASS_INDEX = {
    "aluminium foil": 0,
    "battery": 1,
    "aluminium blister pack": 2,
    "carded blister pack": 3,
    "other plastic bottle": 4,
    "clear plastic bottle": 5,
    "glass bottle": 6,
    "plastic bottle cap": 7,
    "metal bottle cap": 8,
    "broken glass": 9,
    "food can": 10,
    "aerosol": 11,
    "drink can": 12,
    "toilet tube": 13,
    "other carton": 14,
    "egg carton": 15,
    "drink carton": 16,
    "corrugated carton": 17,
    "meal carton": 18,
    "pizza box": 19,
    "paper cup": 20,
    "disposable plastic cup": 21,
    "foam cup": 22,
    "glass cup": 23,
    "other plastic cup": 24,
    "food waste": 25,
    "glass jar": 26,
    "plastic lid": 27,
    "metal lid": 28,
    "other plastic": 29,
    "magazine paper": 30,
    "tissues": 31,
    "wrapping paper": 32,
    "normal paper": 33,
    "paper bag": 34,
    "plastified paper bag": 35,
    "plastic film": 36,
    "six pack rings": 37,
    "garbage bag": 38,
    "other plastic wrapper": 39,
    "single-use carrier bag": 40,
    "polypropylene bag": 41,
    "crisp packet": 42,
    "spread tub": 43,
    "tupperware": 44,
    "disposable food container": 45,
    "foam food container": 46,
    "other plastic container": 47,
    "plastic glooves": 48,
    "plastic utensils": 49,
    "pop tab": 50,
    "rope & strings": 51,
    "scrap metal": 52,
    "shoe": 53,
    "squeezable tube": 54,
    "plastic straw": 55,
    "paper straw": 56,
    "styrofoam piece": 57,
    "unlabeled litter": 58,
    "cigarette": 59
}

# -------------------------
# Load facilities database
# -------------------------
def load_facilities():
    if FACILITY_FILE.exists():
        with open(FACILITY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)["facilities"]
    return []

# -------------------------
# Get user location via IP
# -------------------------
def get_user_location():
    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        data = r.json()
        lat, lon = map(float, data["loc"].split(","))
        return lat, lon
    except:
        return None, None

# -------------------------
# Reverse geocoding
# -------------------------
def get_address_from_coordinates(lat, lon):
    try:
        r = requests.get(
            f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        return r.json().get("display_name", "Unknown Address")
    except:
        return "Unknown Address"

# -------------------------
# Haversine distance
# -------------------------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

# -------------------------
# Nearest disposal centers
# -------------------------
import json
import requests
from math import radians, sin, cos, sqrt, atan2
from pathlib import Path

FACILITY_FILE = Path("facilities.json")

# Map YOLO class name → index
# MUST MATCH your dataset EXACTLY
CLASS_INDEX = {
    "aluminium foil": 0,
    "battery": 1,
    "aluminium blister pack": 2,
    "carded blister pack": 3,
    "other plastic bottle": 4,
    "clear plastic bottle": 5,
    "glass bottle": 6,
    "plastic bottle cap": 7,
    "metal bottle cap": 8,
    "broken glass": 9,
    "food can": 10,
    "aerosol": 11,
    "drink can": 12,
    "toilet tube": 13,
    "other carton": 14,
    "egg carton": 15,
    "drink carton": 16,
    "corrugated carton": 17,
    "meal carton": 18,
    "pizza box": 19,
    "paper cup": 20,
    "disposable plastic cup": 21,
    "foam cup": 22,
    "glass cup": 23,
    "other plastic cup": 24,
    "food waste": 25,
    "glass jar": 26,
    "plastic lid": 27,
    "metal lid": 28,
    "other plastic": 29,
    "magazine paper": 30,
    "tissues": 31,
    "wrapping paper": 32,
    "normal paper": 33,
    "paper bag": 34,
    "plastified paper bag": 35,
    "plastic film": 36,
    "six pack rings": 37,
    "garbage bag": 38,
    "other plastic wrapper": 39,
    "single-use carrier bag": 40,
    "polypropylene bag": 41,
    "crisp packet": 42,
    "spread tub": 43,
    "tupperware": 44,
    "disposable food container": 45,
    "foam food container": 46,
    "other plastic container": 47,
    "plastic glooves": 48,
    "plastic utensils": 49,
    "pop tab": 50,
    "rope & strings": 51,
    "scrap metal": 52,
    "shoe": 53,
    "squeezable tube": 54,
    "plastic straw": 55,
    "paper straw": 56,
    "styrofoam piece": 57,
    "unlabeled litter": 58,
    "cigarette": 59
}

# -------------------------
# Load facilities database
# -------------------------
def load_facilities():
    if FACILITY_FILE.exists():
        with open(FACILITY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)["facilities"]
    return []

# -------------------------
# Get user location via IP
# -------------------------
def get_user_location():
    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        data = r.json()
        lat, lon = map(float, data["loc"].split(","))
        return lat, lon
    except:
        return None, None

# -------------------------
# Reverse geocoding
# -------------------------
def get_address_from_coordinates(lat, lon):
    try:
        r = requests.get(
            f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        return r.json().get("display_name", "Unknown Address")
    except:
        return "Unknown Address"

# -------------------------
# Haversine distance
# -------------------------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

# -------------------------
# Nearest disposal centers
# -------------------------
def find_recycling_centers(waste_type_name, user_lat, user_lon, top_k=3):
    waste_type_name = waste_type_name.lower().strip()

    if waste_type_name not in CLASS_INDEX:
        return []

    waste_index = CLASS_INDEX[waste_type_name]

    facilities = load_facilities()
    results = []

    for f in facilities:

        # Facility must accept this waste type
        if waste_index not in f["accepts_class_indices"]:
            continue

        # ---------- FIX: Safe coordinate handling ----------
        lat = f.get("lat") or f.get("latitude")
        lon = f.get("lng") or f.get("lon") or f.get("longitude")

        if lat is None or lon is None:
            print("⚠ Missing lat/lon for:", f.get("name"))
            continue
        # ---------------------------------------------------

        dist = haversine(user_lat, user_lon, lat, lon)
        # Reverse map: index → name
        INDEX_CLASS = {v: k for k, v in CLASS_INDEX.items()}

# Convert accepted class indices → readable waste names
        accepted_waste = [
            INDEX_CLASS[i].replace("_", " ").title()
            for i in f["accepts_class_indices"]
        ]

        results.append({
            "name": f["name"],
            "latitude": lat,
            "longitude": lon,
            "accepted_waste": accepted_waste,
            "distance_km": round(dist, 2),
            "hours": f.get("hours", "N/A")
        })



    return sorted(results, key=lambda x: x["distance_km"])[:top_k]
