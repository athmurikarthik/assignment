# Object Detection Microservice

A simple AI-powered service that detects objects in images (people, cars, animals, etc.).

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
pip install flask opencv-python numpy pillow requests ultralytics torch torchvision
```

### Step 2: Start Services

**Terminal 1 - AI Backend:**
```bash
cd ai_backend
python app.py
```

**Terminal 2 - UI Backend:**
```bash
cd ui_backend
python app.py
```

### Step 3: Use It
Open browser: **http://localhost:8000**
- Upload an image
- See detected objects
- Download the result

---

## 📁 What You Get

**Input**: Your image (JPG, PNG, etc.)
**Output**: 
- Annotated image with bounding boxes
- JSON file with detection details

**Example**: Upload motorcycle photo → Get image with box around motorcycle + JSON data

---

## 🎯 How It Works

1. Upload image through web interface
2. AI backend detects objects using YOLO model
3. System draws boxes around detected objects
4. Download the result

---

## 📊 What Objects Can It Detect?

80+ types including: person, car, motorcycle, dog, cat, bicycle, bus, etc.

---

## 🔧 Troubleshooting

**Can't start services?**
```bash
pip install flask opencv-python numpy pillow requests ultralytics torch torchvision
```

**Port in use?** 
Close programs using ports 5000 or 8000

**File not found?**
Make sure both services are running

---

## 📂 Project Structure

```
assignment/
├── ai_backend/app.py       # AI detection service
├── ui_backend/app.py        # Web interface
├── outputs/                 # Results folder
├── requirements.txt         # Dependencies
└── README.md               # This file
```

---

## 🎓 Technologies

- **Backend**: Flask (Python)
- **AI Model**: YOLOv8 Nano
- **Frontend**: HTML, CSS, JavaScript
- **Detection**: OpenCV, YOLO

---

That's it! Simple and easy. 🚀