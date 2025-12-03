# OBJECT DETECTION USING YOLOV5

## Overview
Object Detection using YOLOv5 is a computer vision application that performs real-time detection of objects in images and videos. The project combines a FastAPI backend for running YOLOv5 inference with a Streamlit frontend. Users can upload images, capture photos using their device camera, or submit videos to receive annotated outputs with bounding boxes, class labels, and confidence scores and works on even CPU.

Uploaded images are stored in the uploads/ folder and processed by the FastAPI backend using YOLO. The annotated results are saved in the outputs/ folder and immediately returned to the Streamlit UI, where users can preview and download the processed image with a single click.

## Local Setup (Without Docker)
1. Git clone command 
    ```
    https://github.com/vigneshkumar25/ObjectDetection.git
    ```
2. Go in to the project folder
    ```
    cd ObjectDetection
    ```
3. Create & Activate a Virtual Environment
    - Windows
        ```
        python -m venv venv
        venv\Scripts\activate
        ```
    - Mac/Linux 
        ```
        python3 -m venv venv
        source venv/bin/activate
        ```
4. Install Dependencies
    ```
    pip install -r requirements.txt
    ```

5. Start the FastAPI Backend
    ```
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    ```

6. Start the Streamlit Frontend
    ```
    streamlit run app.py
    ```

7. The application will run in localhost.

## Installation Using Docker
1. Git clone command  
    ```
    https://github.com/vigneshkumar25/ObjectDetection.git
    ```
2. Go in to the project folder
    ```
    cd ObjectDetection
    ```
3. Build the Docker Image  
Run this inside your project folder (where the Dockerfile is located):

    ```
    docker build -t yolov5-detection-app .
    ```

4. Run the Docker Container
    ```
    docker run -p 8000:8000 -p 8501:8501 yolov5-detection-app
    ```
5. The application will run in localhost.

