from pathlib import Path
import streamlit as st
import helper
import settings
import json
from recycling_center_helper import find_recycling_centers
from geolocation_helper import get_user_location, get_address_from_coordinates
from streamlit.components.v1 import html as st_html
# MUST BE FIRST UI CALL
st.set_page_config(
    page_title="EcoVision AI - Waste Detection",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# NOW SAFE TO INJECT JAVASCRIPT

if 'latest_detection' not in st.session_state:
    st.session_state['latest_detection'] = None

if 'frozen_object' not in st.session_state:
    st.session_state['frozen_object'] = None

if 'unique_classes' not in st.session_state:
    st.session_state['unique_classes'] = set()

if 'detection_running' not in st.session_state:
    st.session_state['detection_running'] = False

# Minimal and classy CSS styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: #fafafa;
        padding: 2rem;
    }
    
    /* Header styling */
    .header-container {
        background: white;
        padding: 3rem 2.5rem;
        border-radius: 16px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        margin-bottom: 2rem;
        border: 1px solid #e5e7eb;
    }
    
    .main-title {
        font-size: 2.5rem;
        font-weight: 300;
        color: #1f2937;
        margin-bottom: 0.5rem;
        text-align: center;
        letter-spacing: -0.5px;
    }
    
    .subtitle {
        font-size: 1rem;
        color: #6b7280;
        text-align: center;
        margin-top: 0.75rem;
        line-height: 1.6;
        font-weight: 400;
    }
    
    /* Webcam container */
    .webcam-container {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        margin-bottom: 2rem;
        border: 1px solid #e5e7eb;
    }
    
    /* Info boxes */
    .info-box {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        border: 1px solid #e5e7eb;
        transition: all 0.2s ease;
    }
    
    .info-box:hover {
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
    }
    
    .info-title {
        font-size: 1rem;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }
    
    .info-text {
        color: #6b7280;
        line-height: 1.6;
        font-size: 0.9rem;
    }
    
    /* Button styling */
    .stButton>button {
        background: #1f2937;
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 500;
        font-size: 0.95rem;
        transition: all 0.2s ease;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    
    .stButton>button:hover {
        background: #374151;
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Sidebar elements */
    .sidebar-section {
        background: #f9fafb;
        padding: 1.25rem;
        border-radius: 10px;
        margin: 1rem 0;
        border: 1px solid #e5e7eb;
    }
    
    .sidebar-title {
        color: #1f2937;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
    }
    
    .sidebar-text {
        color: #6b7280;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    
    .css-k7vsyb e1nzilvr2 h2{
        color: white;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Animation keyframes */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .animate-fade-in {
        animation: fadeInUp 0.5s ease-out;
    }
    
    /* Divider */
    hr {
        border: none;
        border-top: 1px solid #e5e7eb;
        margin: 1.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header section
st.markdown("""
<div class="header-container animate-fade-in">
    <div class="main-title">EcoVision AI</div>
    <div class="subtitle">
        Intelligent waste segregation system powered by computer vision
    </div>
</div>
""", unsafe_allow_html=True)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    <div class="webcam-container animate-fade-in">
        <h3 style="color: #1f2937; margin-bottom: 1rem; font-weight: 600; font-size: 1.25rem;">Live Detection Feed</h3>
        <p style="color: #6b7280; margin-bottom: 1rem; line-height: 1.6;">
            Start real-time waste detection by clicking the button below. The AI will automatically classify objects into recyclable, non-recyclable, and hazardous categories.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load model
    model_path = Path(settings.DETECTION_MODEL)
    try:
        model = helper.load_model(model_path)
        # Run webcam detection only if not frozen
        if not st.session_state.get('frozen_object'):
            helper.play_webcam(model)
        else:
            st.info("🔒 Detection paused. Clear captured object to resume.")
    except Exception as ex:
        st.error(f"⚠️ Unable to load model. Check the specified path: {model_path}")
        st.error(ex)

    # ---------------------------
    # Capture UI - Fixed to prevent multiple divs
    # ---------------------------
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Create a container for detection status that won't duplicate
    detection_container = st.container()
    
    with detection_container:
        # Only show detection UI if not already frozen
        if not st.session_state.get('frozen_object'):
            if st.session_state.get('latest_detection'):
                detected_obj = st.session_state['latest_detection'].replace("_", " ").title()
                st.markdown(f"""
                <div style="background:#fef3c7;padding:0.75rem;border-radius:8px;border:1px solid #fcd34d;margin-bottom:0.75rem;">
                    <div style="font-weight:600;color:#92400e;">🎯 Detected: {detected_obj}</div>
                    <div style="color:#6b7280;font-size:0.9rem;margin-top:4px;">Click capture to freeze this detection.</div>
                </div>
                """, unsafe_allow_html=True)

                if st.button("📸 Capture Detected Object", key="capture_btn", use_container_width=True):
                    # Freeze the detection
                    st.session_state['frozen_object'] = st.session_state['latest_detection']
                    # Add to unique classes
                    if isinstance(st.session_state['unique_classes'], set):
                        st.session_state['unique_classes'].add(st.session_state['frozen_object'])
                    else:
                        st.session_state['unique_classes'] = {st.session_state['frozen_object']}
                    st.experimental_rerun()

        # Show frozen object info
        if st.session_state.get('frozen_object'):
            frozen_obj = st.session_state['frozen_object'].replace("_", " ").title()
            st.markdown(f"""
            <div style="background:#dcfce7;padding:0.75rem;border-radius:8px;border:1px solid #86efac;margin-top:0.75rem;">
                <div style="font-weight:600;color:#065f46;">📌 Captured Object: {frozen_obj}</div>
                <div style="color:#6b7280;font-size:0.9rem;margin-top:4px;">This detection is frozen. Clear to resume live detection.</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🔄 Clear Captured Object", key="clear_capture", use_container_width=True):
                st.session_state['frozen_object'] = None
                st.session_state['latest_detection'] = None
                st.experimental_rerun()

with col2:
    # Waste categories info
    st.markdown("""
    <div class="info-box animate-fade-in">
        <div class="info-title">♻️ Recyclable Waste</div>
        <div class="info-text">
            Paper, cardboard, glass bottles, metal cans, plastic bottles, and containers.
        </div>
    </div>
    
    <div class="info-box animate-fade-in">
        <div class="info-title">🗑️ Non-Recyclable</div>
        <div class="info-text">
            Food waste, ceramics, contaminated materials, and mixed composites.
        </div>
    </div>
    
    <div class="info-box animate-fade-in">
        <div class="info-title">⚠️ Hazardous Waste</div>
        <div class="info-text">
            Batteries, electronics, chemicals, medical waste, and toxic materials.
        </div>
    </div>
    """, unsafe_allow_html=True)

# Sidebar content
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0 1rem 0;">
        <h2 style="color: #1f2937; font-size: 1.5rem; margin-bottom: 0.5rem; font-weight: 600;">Detection Console</h2>
        <p style="color: #6b7280; font-size: 0.9rem;">
            Monitor and control detection
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Detection status
    status = "Frozen" if st.session_state.get('frozen_object') else "Active"
    status_color = "#f59e0b" if st.session_state.get('frozen_object') else "#10b981"
    
    st.markdown(f"""
    <div class="sidebar-section">
        <div class="sidebar-title">System Status</div>
        <div class="sidebar-text">
            <strong>Model:</strong> Active<br>
            <strong>Camera:</strong> Connected<br>
            <strong>Detection:</strong> <span style="color: {status_color}; font-weight: 600;">{status}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="sidebar-section">
        <div class="sidebar-title">About</div>
        <div class="sidebar-text">
            EcoVision AI uses advanced machine learning to automatically identify and classify waste materials in real-time, helping create a more sustainable future.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Geolocation and Disposal Centers
    st.markdown("""
    <div class="sidebar-section" style="border-left: 3px solid #1f2937;">
        <div class="sidebar-title">📍 Nearest Disposal Centers</div>
        <div class="sidebar-text" style="margin-bottom: 1rem;">
            Find recycling centers near you for detected items
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Get recommended centers based on detected items
    detected_items = st.session_state.get('unique_classes', set())
    
    # Determine which types of centers to show
    show_recyclable = any(item in settings.RECYCLABLE for item in detected_items) if detected_items else True
    show_general = any(item in settings.NON_RECYCLABLE for item in detected_items) if detected_items else True
    show_hazardous = any(item in settings.HAZARDOUS for item in detected_items) if detected_items else True
    
    # Display detected items
    if detected_items:
        item_list = ", ".join([item.replace("_", " ").title() for item in list(detected_items)[:3]])
        st.markdown(f"""
        <div style="background: #f0fdf4; padding: 0.75rem; border-radius: 8px; margin-bottom: 1rem; border: 1px solid #86efac;">
            <div style="color: #166534; font-size: 0.85rem; font-weight: 500;">
                🎯 Detected: {item_list}
            </div>
        </div>
        """, unsafe_allow_html=True)

st.sidebar.markdown("### 📍 Get My Location")

with st.sidebar:
    if st.button("📌 Detect My GPS"):
        lat, lon = get_user_location()

        # Always store the result (browser GPS → IP → default)
        st.session_state["user_lat"] = lat
        st.session_state["user_lon"] = lon

        address = get_address_from_coordinates(lat, lon)

        # Browser GPS was used (JS executed)
        if "browser_gps" in st.session_state:
            st.success(
                f"📍 Latitude: {lat}\n"
                f"📍 Longitude: {lon}\n\n"
                f"🏠 Address: {address}"
            )
        else:
            # Fallback mode (IP-based or default)
            st.warning("⚠️ GPS blocked — using fallback location.")
            st.info(
                f"📍 Latitude: {lat}\n"
                f"📍 Longitude: {lon}\n\n"
                f"📌 Address: {address}"
            )



    # Display disposal centers
    st.markdown("<div style='margin-top: 0.5rem;'>", unsafe_allow_html=True)
    
    if show_recyclable:
        accepts_text = "Paper, Plastic, Glass, Metal"
        if detected_items:
            recyclable_detected = [item.replace("_", " ").title() for item in detected_items if item in settings.RECYCLABLE]
            if recyclable_detected:
                accepts_text = ", ".join(recyclable_detected[:3])
        
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 8px; margin-bottom: 0.75rem; border: 1px solid #e5e7eb;">
            <div style="font-weight: 600; color: #1f2937; font-size: 0.9rem; margin-bottom: 0.25rem;">
                ♻️ Green Recycling Hub
            </div>
            <div style="color: #6b7280; font-size: 0.8rem; line-height: 1.5;">
                <strong>Distance:</strong> 1.2 km<br>
                <strong>Accepts:</strong> {accepts_text}<br>
                <strong>Hours:</strong> 9 AM - 6 PM
            </div>
            <a href="https://www.google.com/maps/search/recycling+center+near+me" target="_blank" style="color: #1f2937; font-size: 0.8rem; text-decoration: underline; margin-top: 0.5rem; display: inline-block;">View on Map →</a>
        </div>
        """, unsafe_allow_html=True)
    
    if show_general:
        st.markdown("""
        <div style="background: white; padding: 1rem; border-radius: 8px; margin-bottom: 0.75rem; border: 1px solid #e5e7eb;">
            <div style="font-weight: 600; color: #1f2937; font-size: 0.9rem; margin-bottom: 0.25rem;">
                🗑️ City Waste Center
            </div>
            <div style="color: #6b7280; font-size: 0.8rem; line-height: 1.5;">
                <strong>Distance:</strong> 2.8 km<br>
                <strong>Accepts:</strong> All Waste Types<br>
                <strong>Hours:</strong> 24/7
            </div>
            <a href="https://www.google.com/maps/search/waste+management+center+near+me" target="_blank" style="color: #1f2937; font-size: 0.8rem; text-decoration: underline; margin-top: 0.5rem; display: inline-block;">View on Map →</a>
        </div>
        """, unsafe_allow_html=True)
    
    if show_hazardous:
        accepts_text = "Batteries, E-waste, Chemicals"
        if detected_items:
            hazardous_detected = [item.replace("_", " ").title() for item in detected_items if item in settings.HAZARDOUS]
            if hazardous_detected:
                accepts_text = ", ".join(hazardous_detected[:3])
        
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 8px; border: 1px solid #e5e7eb;">
            <div style="font-weight: 600; color: #1f2937; font-size: 0.9rem; margin-bottom: 0.25rem;">
                ⚠️ Hazmat Collection Point
            </div>
            <div style="color: #6b7280; font-size: 0.8rem; line-height: 1.5;">
                <strong>Distance:</strong> 4.5 km<br>
                <strong>Accepts:</strong> {accepts_text}<br>
                <strong>Hours:</strong> Mon-Sat, 10 AM - 4 PM
            </div>
            <a href="https://www.google.com/maps/search/hazardous+waste+disposal+near+me" target="_blank" style="color: #1f2937; font-size: 0.8rem; text-decoration: underline; margin-top: 0.5rem; display: inline-block;">View on Map →</a>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; color: #9ca3af; font-size: 0.8rem; margin-top: 2rem;">
        Version 1.0 • Powered by AI
    </div>
    """, unsafe_allow_html=True)

# Footer info
st.markdown("""
<div style="margin-top: 3rem; padding: 2rem; background: white; border-radius: 16px; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08); border: 1px solid #e5e7eb;">
    <div style="text-align: center;">
        <h3 style="color: #1f2937; margin-bottom: 1rem; font-weight: 600;">Making a Difference Together</h3>
        <p style="color: #6b7280; font-size: 0.95rem; line-height: 1.8;">
            Every correctly sorted item contributes to a cleaner environment. Our AI-powered system helps reduce contamination in recycling streams and ensures proper handling of hazardous materials.
        </p>
    </div>
</div>
""", unsafe_allow_html=True)
# USE SAVED GPS ONLY
latitude = st.session_state.get("user_lat")
longitude = st.session_state.get("user_lon")

if st.session_state.get('frozen_object'):
    frozen_item = st.session_state['frozen_object'].replace("_", " ")

    st.markdown(f"### ♻️ Nearest Disposal Centers for {frozen_item.title()}")

    if latitude and longitude:
        centers = find_recycling_centers(frozen_item, latitude, longitude)
        if centers:
            for c in centers:
                address = get_address_from_coordinates(c["latitude"], c["longitude"])
                maps_url = f"https://www.google.com/maps/search/?api=1&query={c['latitude']},{c['longitude']}"

                # Create badges for accepted waste types
                badges = "".join([
                    f"""
                    <span style="
                        display:inline-block;
                        background:#e0f2fe;
                        color:#0369a1;
                        font-size:0.75rem;
                        padding:4px 8px;
                        border-radius:6px;
                        margin-right:6px;
                        margin-bottom:6px;
                    ">
                        {waste}
                    </span>
                    """ 
                    for waste in c["accepted_waste"]
                ])

                card_html = f"""
                <div style="
                    background:#ffffff;
                    padding:20px;
                    margin-bottom:22px;
                    border-radius:14px;
                    border:1px solid #e5e7eb;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.05);
                    font-family:Inter, sans-serif;
                ">
                    <a href="{maps_url}" target="_blank" style="text-decoration:none; color:inherit;">
                        <h4 style="
                            margin:0 0 10px 0;
                            font-size:1.1rem;
                            color:#1f2937;
                        ">
                            ♻️ {c['name']}
                        </h4>

                        <div style="margin-bottom: 10px;">
                            {badges}
                        </div>

                        <p style="margin:10px 0 0; color:#4b5563; font-size:0.9rem;">
                            <strong>📏 Distance:</strong> {c['distance_km']} km<br>
                            <strong>📍 Address:</strong> {address}<br>
                            <strong>⏰ Hours:</strong> {c['hours']}
                        </p>

                        <div style="margin-top:12px; color:#2563eb; font-size:0.9rem;">
                            🌐 Open in Google Maps →
                        </div>
                    </a>
                </div>
                """

                st_html(card_html, height=230)