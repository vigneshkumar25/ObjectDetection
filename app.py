import requests
from PIL import Image
import io
import json
import streamlit as st
import uuid
import tempfile

API_URL_IMAGE = "http://127.0.0.1:8000/detect"
API_URL_VIDEO = "http://127.0.0.1:8000/detect_video"


st.set_page_config(page_title="YOLO Detection App", layout="wide")

if "page" not in st.session_state:
    st.session_state.page = "home"

if "history" not in st.session_state:
    st.session_state.history = []

if "camera_image" not in st.session_state:
    st.session_state.camera_image = None


def go_to(page_name):
    st.session_state.page = page_name
    st.rerun()


# HOME PAGE
def home_page():
    st.title("OBJECT DETECTION USING YOLOv5")
    st.write("Upload an image, capture from camera, or detect from video.")

    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])

    if uploaded_file:
        st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)

        if st.button("Run Detection"):
            with st.spinner("Running YOLO inference..."):

                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                response = requests.post(API_URL_IMAGE, files=files)

                if response.status_code != 200:
                    st.error("FastAPI Error")
                    st.write(response.text)
                    return

                result = response.json()
                result["uploaded_image_name"] = uploaded_file.name

                st.session_state.result = result
                st.session_state.history.append(result)

                go_to("output")

    st.markdown("---")

    if st.button("📷 Capture from Camera"):
        go_to("camera")

    if st.button("🎥 Video Detection"):
        go_to("video")

    st.markdown("---")

    if st.button("View Detection History"):
        go_to("history")


# CAMERA PAGE
def camera_page():
    st.title("📷 Capture Image From Camera")

    camera_file = st.camera_input("Take a picture")

    if camera_file:
        st.image(camera_file, caption="Captured Image", use_container_width=True)

        if st.button("Run Detection on Camera Image"):
            with st.spinner("Running YOLO inference..."):

                cam_filename = f"camera_{uuid.uuid4().hex}.jpg"

                files = {"file": (cam_filename, camera_file.getvalue(), "image/jpeg")}
                response = requests.post(API_URL_IMAGE, files=files)

                if response.status_code != 200:
                    st.error("FastAPI Error")
                    st.write(response.text)
                    return

                result = response.json()
                result["uploaded_image_name"] = cam_filename

                st.session_state.result = result
                st.session_state.history.append(result)

                go_to("output")

    st.markdown("---")
    if st.button("⬅ Back to Home"):
        go_to("home")

# VIDEO DETECTION PAGE 
def video_page():
    st.title("🎥 Video Object Detection")

    uploaded_video = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])

    if uploaded_video:
        st.video(uploaded_video)

        if st.button("Run Video Detection"):
            with st.spinner("Processing video... This may take some time."):

                temp_video = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
                temp_video.write(uploaded_video.read())
                temp_video.seek(0)

                files = {"file": (uploaded_video.name, temp_video, uploaded_video.type)}
                response = requests.post(API_URL_VIDEO, files=files)

                if response.status_code != 200:
                    st.error("FastAPI Error while processing video")
                    st.write(response.text)
                    return

                output_path = "annotated_video.mp4"
                with open(output_path, "wb") as f:
                    f.write(response.content)

                st.markdown("## Download to see the result")

                st.download_button(
                    "⬇ Download Annotated Video",
                    open(output_path, "rb").read(),
                    file_name="annotated_video.mp4",
                    mime="video/mp4"
                )

    st.markdown("---")
    if st.button("⬅ Back to Home"):
        go_to("home")


# OUTPUT PAGE
def output_page():
    result = st.session_state.get("result", None)
    if not result:
        st.warning("No result found.")
        go_to("home")

    st.title("Detection Results")

    annotated_file = result.get("annotated_image")
    if not annotated_file:
        st.error("Missing annotated image.")
        go_to("home")

    annotated_url = f"http://127.0.0.1:8000/outputs/{annotated_file}"
    img_response = requests.get(annotated_url)

    col1, col2 = st.columns([1.3, 1.3])

    with col1:
        st.subheader("Annotated Image")
        if img_response.status_code == 200:
            image = Image.open(io.BytesIO(img_response.content))
            st.image(image, use_container_width=True)

            st.download_button(
                "⬇ Download Annotated Image",
                img_response.content,
                file_name=annotated_file,
                mime="image/jpeg"
            )
        else:
            st.error("Failed to load image.")

    with col2:
        st.subheader("Detection JSON")
        pretty_json = json.dumps(result["detections"], indent=4)
        st.code(pretty_json, language="json")

        st.download_button(
            "⬇ Download JSON Output",
            pretty_json,
            file_name=result.get("json_file", "detections.json"),
            mime="application/json"
        )

    st.markdown("---")
    if st.button("⬅ Back to Home"):
        go_to("home")
    if st.button("View History"):
        go_to("history")


# HISTORY PAGE

def history_page():
    st.title("Detection History")

    if not st.session_state.history:
        st.info("No past detections found.")
        if st.button("⬅ Back to Home"):
            go_to("home")
        return

    for i, entry in enumerate(st.session_state.history[::-1], 1):
        st.markdown(f"### Detection #{i}")

        annotated_file = entry.get("annotated_image")
        if not annotated_file:
            st.warning("Missing annotated image.")
            continue

        img_url = f"http://127.0.0.1:8000/outputs/{annotated_file}"
        img_resp = requests.get(img_url)

        cols = st.columns([1.3, 1.3])

        with cols[0]:
            if img_resp.status_code == 200:
                img = Image.open(io.BytesIO(img_resp.content))
                st.image(img, caption=entry.get("uploaded_image_name", ""), use_container_width=True)
            else:
                st.error("Image unavailable.")

        with cols[1]:
            st.code(json.dumps(entry["detections"], indent=4), language="json")

        st.markdown("---")

    if st.button("⬅ Back to Home"):
        go_to("home")


if st.session_state.page == "home":
    home_page()
elif st.session_state.page == "camera":
    camera_page()
elif st.session_state.page == "video":
    video_page()
elif st.session_state.page == "output":
    output_page()
elif st.session_state.page == "history":
    history_page()
