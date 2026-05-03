# AI-Based Traffic Detection System

YOLOv8-powered vehicle detection with web dashboard.

## Features
- Real-time vehicle detection
- Unique counting (no duplicates)
- MySQL database storage
- Interactive web dashboard with charts

## Tech Stack
- Python, YOLOv8, OpenCV
- Flask, MySQL
- HTML/CSS/JavaScript, Chart.js

## Setup
```bash
conda create -n traffic_ai_env python=3.10
conda activate traffic_ai_env
pip install ultralytics opencv-python flask mysql-connector-python
```

## Run
```bash
python scripts/vehicle_detection_with_mysql.py
python scripts/app.py
```

## Author
Mohd Sultan
