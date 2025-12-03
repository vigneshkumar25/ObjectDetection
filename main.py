from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import json
import cv2
from PIL import Image
from ultralytics import YOLO
import uuid

app = FastAPI(title="Simple YOLOv5n FastAPI Backend")

MODEL = YOLO("yolov5n.pt")

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# IMAGE DETECTION 

@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    if not file.content_type.startswith("image"):
        raise HTTPException(status_code=400, detail="Upload an image file.")

    img_path = UPLOAD_DIR / file.filename
    with open(img_path, "wb") as f:
        f.write(await file.read())

    results = MODEL.predict(
        source=str(img_path),
        imgsz=640,
        conf=0.35,
        device="cpu",
        verbose=False
    )

    res = results[0]
    names = MODEL.names

    detections = []
    for box in res.boxes:
        xyxy = box.xyxy[0].tolist()
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        detections.append({
            "class_id": cls_id,
            "class_name": names[cls_id],
            "confidence": round(conf, 4),
            "bbox_xyxy": [round(float(v), 2) for v in xyxy]
        })

    json_name = f"{img_path.stem}.json"
    json_path = OUTPUT_DIR / json_name
    with open(json_path, "w") as jf:
        json.dump({
            "input_image": file.filename,
            "detections": detections
        }, jf, indent=4)

    annotated = res.plot()
    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
    annotated_img = Image.fromarray(annotated_rgb)

    annotated_name = f"{img_path.stem}_annotated.jpg"
    annotated_path = OUTPUT_DIR / annotated_name
    annotated_img.save(annotated_path)

    return {
        "message": "success",
        "json_file": json_name,
        "annotated_image": annotated_name,
        "detections": detections
    }


# VIDEO DETECTION
@app.post("/detect_video")
async def detect_video(file: UploadFile = File(...)):

    if not file.content_type.startswith("video"):
        raise HTTPException(status_code=400, detail="Upload a video file.")

    unique_id = uuid.uuid4().hex
    input_path = UPLOAD_DIR / f"video_{unique_id}.mp4"
    output_path = OUTPUT_DIR / f"video_{unique_id}_annotated.mp4"

    # Save uploaded video
    with open(input_path, "wb") as f:
        f.write(await file.read())

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise HTTPException(status_code=500, detail="Could not read video")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = MODEL(frame)[0]
        annotated = results.plot()
        out.write(annotated)

    cap.release()
    out.release()

    return FileResponse(str(output_path), media_type="video/mp4")

# SERVE OUTPUT FILES

@app.get("/outputs/{file_name}")
def get_output_file(file_name: str):
    file_path = OUTPUT_DIR / file_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)
