from ultralytics import YOLO
import time
import streamlit as st
import cv2
import settings
import threading
from datetime import datetime

# -------------------------------------------
# CLEAR MESSAGES
# -------------------------------------------
def sleep_and_clear_success():
    time.sleep(3)
    st.session_state['recyclable_placeholder'].empty()
    st.session_state['non_recyclable_placeholder'].empty()
    st.session_state['hazardous_placeholder'].empty()

# -------------------------------------------
# LOAD MODEL
# -------------------------------------------
def load_model(model_path):
    model = YOLO(model_path)
    return model

# -------------------------------------------
# WASTE CLASSIFICATION
# -------------------------------------------
def classify_waste_type(detected_items):
    recyclable_items = set(detected_items) & set(settings.RECYCLABLE)
    non_recyclable_items = set(detected_items) & set(settings.NON_RECYCLABLE)
    hazardous_items = set(detected_items) & set(settings.HAZARDOUS)
    return recyclable_items, non_recyclable_items, hazardous_items

def remove_dash_from_class_name(class_name):
    return class_name.replace("_", " ")

# -------------------------------------------
# DISPLAY DETECTION
# -------------------------------------------
def _display_detected_frames(model, st_frame, image, enable_prediction=True):

    # Stability fix: track missed frames
    if "no_det_frames" not in st.session_state:
        st.session_state["no_det_frames"] = 0

    if not enable_prediction:
        st_frame.image(image, channels="BGR")
        return

    conf = st.session_state.get('conf_threshold', 0.3)
    res = model.predict(image, conf=conf)

    # Debug info setup
    if 'debug_info' not in st.session_state:
        st.session_state['debug_info'] = st.sidebar.empty()

    detection_count = len(res[0].boxes) if len(res) > 0 else 0
    st.session_state['debug_info'].info(f"🔍 Detections found: {detection_count}")

    # Create placeholders if missing
    if 'unique_classes' not in st.session_state:
        st.session_state['unique_classes'] = set()
    if 'recyclable_placeholder' not in st.session_state:
        st.session_state['recyclable_placeholder'] = st.sidebar.empty()
    if 'non_recyclable_placeholder' not in st.session_state:
        st.session_state['non_recyclable_placeholder'] = st.sidebar.empty()
    if 'hazardous_placeholder' not in st.session_state:
        st.session_state['hazardous_placeholder'] = st.sidebar.empty()
    if "latest_detection" not in st.session_state:
        st.session_state["latest_detection"] = None

    names = model.names

    for result in res:
        new_classes = set([names[int(c)] for c in result.boxes.cls])

        # Debug text
        if len(result.boxes) > 0:
            debug_text = "Detections:\n"
            for cls, conf in zip(result.boxes.cls, result.boxes.conf):
                debug_text += f" • {names[int(cls)]}: {conf:.2f}\n"
            st.session_state['debug_info'].text(debug_text)

        # --------------------------------------
        # NEW: Stable detection logic fix
        # --------------------------------------
        if len(new_classes) > 0:
            detected_class = list(new_classes)[0]
            st.session_state["latest_detection"] = detected_class
            st.session_state["no_det_frames"] = 0
        else:
            st.session_state["no_det_frames"] += 1
            if st.session_state["no_det_frames"] > 5:
                st.session_state["latest_detection"] = None

        # Classification UI updates
        if new_classes != st.session_state['unique_classes']:
            st.session_state['unique_classes'] = new_classes

            st.session_state['recyclable_placeholder'].markdown('')
            st.session_state['non_recyclable_placeholder'].markdown('')
            st.session_state['hazardous_placeholder'].markdown('')

            detected_items = st.session_state['unique_classes']
            recyclable_items, non_recyclable_items, hazardous_items = classify_waste_type(detected_items)

            if recyclable_items:
                txt = "\n- ".join(remove_dash_from_class_name(i) for i in recyclable_items)
                st.session_state['recyclable_placeholder'].markdown(
                    f"<div class='stRecyclable'>Recyclable items:\n\n- {txt}</div>", unsafe_allow_html=True
                )

            if non_recyclable_items:
                txt = "\n- ".join(remove_dash_from_class_name(i) for i in non_recyclable_items)
                st.session_state['non_recyclable_placeholder'].markdown(
                    f"<div class='stNonRecyclable'>Non-Recyclable items:\n\n- {txt}</div>", unsafe_allow_html=True
                )

            if hazardous_items:
                txt = "\n- ".join(remove_dash_from_class_name(i) for i in hazardous_items)
                st.session_state['hazardous_placeholder'].markdown(
                    f"<div class='stHazardous'>Hazardous items:\n\n- {txt}</div>", unsafe_allow_html=True
                )

            threading.Thread(target=sleep_and_clear_success).start()

    # Show plotted frame
    res_plotted = res[0].plot()
    st_frame.image(res_plotted, channels="BGR")

# -------------------------------------------
# MAIN WEBCAM FUNCTION
# -------------------------------------------
def play_webcam(model):
    source_webcam = settings.WEBCAM_PATH
    
    # -------------------------------------
    # Sidebar Info
    # -------------------------------------
    st.sidebar.markdown("### 🤖 Model Info")
    st.sidebar.text(f"Classes: {len(model.names)}")

    with st.sidebar.expander("📋 Detectable Objects"):
        for idx, name in model.names.items():
            st.text(f"{idx}: {name}")

    st.sidebar.markdown("### ⚙️ Detection Settings")
    conf_threshold = st.sidebar.slider(
        "Confidence Threshold",
        0.1, 1.0, 0.3, 0.05
    )
    st.session_state["conf_threshold"] = conf_threshold

    # -------------------------------------
    # Session State Initialization
    # -------------------------------------
    if "camera_running" not in st.session_state:
        st.session_state["camera_running"] = False
    if "capture_requested" not in st.session_state:
        st.session_state["capture_requested"] = False
    if "captured_objects" not in st.session_state:
        st.session_state["captured_objects"] = []
    if "frame_count" not in st.session_state:
        st.session_state["frame_count"] = 0
    if "latest_detection" not in st.session_state:
        st.session_state["latest_detection"] = None
    if "stable_detection" not in st.session_state:
        st.session_state["stable_detection"] = None
    if "stable_detection_count" not in st.session_state:
        st.session_state["stable_detection_count"] = 0
    if "show_capture_button" not in st.session_state:
        st.session_state["show_capture_button"] = False

    # -------------------------------------
    # Show Capture History
    # -------------------------------------
    if st.session_state["captured_objects"]:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📋 Captured Objects")
        for obj in reversed(st.session_state["captured_objects"][-5:]):
            st.sidebar.text(f"• {obj['object']} ({obj['timestamp']})")

    # -------------------------------------
    # Start / Stop Buttons
    # -------------------------------------
    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶️ Start Detection", disabled=st.session_state["camera_running"]):
            st.session_state["camera_running"] = True

    with col2:
        if st.button("⏹️ Stop Detection", disabled=not st.session_state["camera_running"]):
            st.session_state["camera_running"] = False

    # -------------------------------------
    # CAPTURE BUTTON - Show outside loop, triggered by session state
    # -------------------------------------
    if st.session_state.get("show_capture_button", False):
        stable_obj = st.session_state.get("stable_detection")
        if stable_obj:
            st.sidebar.markdown("---")
            st.sidebar.info(f"🎯 Detecting: {remove_dash_from_class_name(stable_obj)}")
            
            if st.sidebar.button("📸 Capture This Object", key="capture_btn"):
                st.session_state["capture_requested"] = True

    # -------------------------------------
    # CAMERA LOOP
    # -------------------------------------
    if st.session_state["camera_running"]:
        vid = cv2.VideoCapture(source_webcam)

        st_frame = st.empty()
        status = st.sidebar.empty()
        detection_info = st.sidebar.empty()
        capture_button_placeholder = st.sidebar.empty()
        
        status.info("📹 Camera Active")
        
        # Initialize stable detection tracking
        if "stable_detection" not in st.session_state:
            st.session_state["stable_detection"] = None
        if "stable_detection_count" not in st.session_state:
            st.session_state["stable_detection_count"] = 0

        while st.session_state["camera_running"]:
            ok, frame = vid.read()
            if not ok:
                status.error("Camera error ❌")
                break

            st.session_state["frame_count"] += 1

            # Display + detect
            _display_detected_frames(model, st_frame, frame, enable_prediction=True)

            # Get current detection
            detected = st.session_state.get("latest_detection")
            
            # Stabilize detection - require 3 consecutive frames with same object
            if detected:
                if detected == st.session_state["stable_detection"]:
                    st.session_state["stable_detection_count"] += 1
                else:
                    st.session_state["stable_detection"] = detected
                    st.session_state["stable_detection_count"] = 1
            else:
                # If no detection for 10 frames, clear stable detection
                if st.session_state["stable_detection_count"] > 0:
                    st.session_state["stable_detection_count"] -= 1
                if st.session_state["stable_detection_count"] == 0:
                    st.session_state["stable_detection"] = None
            
            # Only show button if detection is stable (3+ consecutive frames)
            if st.session_state["stable_detection"] and st.session_state["stable_detection_count"] >= 3:
                stable_obj = st.session_state["stable_detection"]
                detection_info.info(f"🎯 Detecting: {remove_dash_from_class_name(stable_obj)}")
                
                # Show capture button with stable key
                if capture_button_placeholder.button("📸 Capture This Object", key="capture_stable"):
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    recyclable, non_recyclable, hazardous = classify_waste_type([stable_obj])

                    capture_data = {
                        "object": remove_dash_from_class_name(stable_obj),
                        "timestamp": timestamp,
                        "recyclable": bool(recyclable),
                        "non_recyclable": bool(non_recyclable),
                        "hazardous": bool(hazardous)
                    }

                    st.session_state["captured_objects"].append(capture_data)
                    status.success(f"✅ Captured: {capture_data['object']}")
                    time.sleep(1)
            else:
                detection_info.empty()
                capture_button_placeholder.empty()

            time.sleep(0.01)

        vid.release()
        detection_info.empty()
        capture_button_placeholder.empty()
        status.success("🟢 Camera Stopped")
        
        # Reset stable detection on stop
        st.session_state["stable_detection"] = None
        st.session_state["stable_detection_count"] = 0

    else:
        st.info("▶ Click Start Detection to begin")