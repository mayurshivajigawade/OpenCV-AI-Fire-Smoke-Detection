# 🔥 PyroGuard - Real-Time AI Fire Detection System

PyroGuard is a modern, lightweight, real-time computer vision application for detecting fire and flames across images, video files, and live webcam surveillance feeds.

Built using **OpenCV** and **Flask**, it features a sleek dark-mode glassmorphism dashboard with real-time telemetry, visual bounding boxes, confidence scoring, and audible hazard alarms.

---

## 📸 Screenshots

> *Add your project screenshots below by replacing the image paths:*

### 1. Dashboard Overview
![PyroGuard Dashboard](docs/screenshots/s1.png)

### 2. Image Detection Output
![Image Fire Detection](docs/screenshots/s2.png)

### 3. Live Webcam Surveillance
![Webcam Fire Detection](docs/screenshots/s4.png)

---

## ✨ Features

- **🔥 OpenCV Fire & Flame Detection**: Uses HSV color space thresholding, Gaussian blurring, morphological filtering, and contour analysis to detect flame signatures instantly.
- **📷 3 Input Sources Supported**:
  - **Image Upload**: Drag & drop static image files (JPG, PNG, WEBP).
  - **Video File**: Analyze video clips frame-by-frame (MP4, AVI, MOV).
  - **Live Webcam Stream**: Real-time surveillance camera monitoring.
- **📊 Real-Time Metrics & Telemetry**:
  - System Status Badge (`Ready` / `FIRE ALERT`).
  - Flame Count Indicator.
  - Max Confidence Score (%).
  - Real-time Processing Speed (FPS) for live streams.
- **🎛️ Interactive Controls**:
  - Sensitivity adjustment slider (10% to 90%).
  - Audio alarm toggle for hazard sound alerts.
- **⚡ Lightweight & Fast**: Procedural Python implementation requiring zero heavy weight files or GPU dependencies (~30+ FPS on CPU).

---

## 📁 Project Structure

```text
OpenCV_Fire_Smoking_Detection/
├── app.py                  # Flask Web Server & REST API
├── fire_detector.py        # OpenCV Fire Detection Engine (Procedural)
├── requirements.txt        # Python Dependencies
├── README.md               # Documentation
├── templates/
│   └── index.html          # Web Dashboard UI
└── static/
    ├── css/
    │   └── style.css       # Dark Glassmorphism Design System
    └── js/
        └── main.js         # Frontend Logic & Dynamic Telemetry
```

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure Python **3.8+** is installed on your computer.

### 2. Installation
Install required dependencies using pip:

```bash
pip install -r requirements.txt
```

### 3. Run the Application
Launch the Flask web server:

```bash
python app.py
```

### 4. Access the Dashboard
Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

---

## ☁️ Deploying on Render (Render.com)

This application is fully optimized for cloud deployment on [Render](https://render.com).

### Quick Deployment Steps:

1. **Push Code to GitHub**: Make sure all changes (including `Procfile`, `render.yaml`, and `requirements.txt`) are committed and pushed to your repository.
2. **Log in to Render**: Go to [dashboard.render.com](https://dashboard.render.com/) and click **New +** -> **Web Service**.
3. **Connect Repository**: Select your GitHub repository.
4. **Configure Settings**:
   - **Name**: `opencv-fire-detection`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. **Deploy**: Click **Create Web Service**.

> **Note on Live Camera**: The live camera uses the browser's native camera (`navigator.mediaDevices.getUserMedia`), enabling seamless live camera detection when deployed on Render!

---

## 🛠️ Technology Stack

- **Backend**: Python 3, Flask
- **Computer Vision**: OpenCV (`cv2`), NumPy
- **Frontend**: HTML5, Vanilla CSS (Glassmorphism), JavaScript (Fetch API, HTML5 Canvas)

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
