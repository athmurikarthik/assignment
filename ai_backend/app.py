import os
import cv2
import json
import numpy as np
from flask import Flask, request, jsonify, send_file, render_template_string
from ultralytics import YOLO
import base64
from PIL import Image
import io
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Initialize YOLO model
model = YOLO('yolov8n.pt')  # Using YOLOv8 nano for lightweight detection

# Create directories if they don't exist
# Get the parent directory (project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.environ.get('UPLOAD_DIR', os.path.join(BASE_DIR, 'uploads'))
OUTPUT_DIR = os.environ.get('OUTPUT_DIR', os.path.join(BASE_DIR, 'outputs'))

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
print(f"AI Backend initialized - Output directory: {OUTPUT_DIR}")

# Flask configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

def process_image(image_path):
    """
    Process image with YOLO model and return detection results
    """
    try:
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return None, "Could not load image"
        
        # Run YOLO detection
        results = model(image)
        
        detections = []
        annotated_image = image.copy()
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    class_name = model.names[class_id]
                    
                    # Only include detections with confidence > 0.5
                    if confidence > 0.5:
                        detection = {
                            "class": class_name,
                            "confidence": float(confidence),
                            "bbox": {
                                "x1": float(x1),
                                "y1": float(y1),
                                "x2": float(x2),
                                "y2": float(y2)
                            }
                        }
                        detections.append(detection)
                        
                        # Draw bounding box on image
                        cv2.rectangle(annotated_image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(annotated_image, f"{class_name}: {confidence:.2f}", 
                                   (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return annotated_image, detections
        
    except Exception as e:
        return None, str(e)

@app.route('/detect', methods=['POST'])
def detect_objects():
    """
    Flask API endpoint to receive image and return detection results
    """
    try:
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({"error": "No image file selected"}), 400
        
        # Secure filename and save uploaded image
        filename = secure_filename(file.filename)
        upload_path = os.path.join(UPLOAD_DIR, filename)
        file.save(upload_path)
        
        # Process image
        annotated_image, detections = process_image(upload_path)
        
        if annotated_image is None:
            return jsonify({"error": f"Failed to process image: {detections}"}), 500
        
        # Save annotated image
        output_filename = f"annotated_{filename}"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        cv2.imwrite(output_path, annotated_image)
        print(f"Saved annotated image to: {output_path}")
        
        # Save JSON results
        json_filename = f"results_{filename.split('.')[0]}.json"
        json_path = os.path.join(OUTPUT_DIR, json_filename)
        
        result_data = {
            "image_name": filename,
            "detections": detections,
            "total_objects": len(detections),
            "annotated_image": output_filename
        }
        
        with open(json_path, 'w') as f:
            json.dump(result_data, f, indent=2)
        
        # Clean up uploaded file
        os.remove(upload_path)
        
        return jsonify({
            "success": True,
            "results": result_data,
            "message": f"Detected {len(detections)} objects"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/detect', methods=['POST'])
def api_detect_objects():
    """
    Alternative Flask API endpoint with different response format
    """
    try:
        if 'image' not in request.files:
            return {"status": "error", "message": "No image file provided"}, 400
        
        file = request.files['image']
        if file.filename == '':
            return {"status": "error", "message": "No image file selected"}, 400
        
        # Secure filename and save uploaded image
        filename = secure_filename(file.filename)
        upload_path = os.path.join('uploads', filename)
        file.save(upload_path)
        
        # Process image
        annotated_image, detections = process_image(upload_path)
        
        if annotated_image is None:
            return {"status": "error", "message": f"Failed to process image: {detections}"}, 500
        
        # Save annotated image
        output_filename = f"annotated_{filename}"
        output_path = os.path.join('outputs', output_filename)
        cv2.imwrite(output_path, annotated_image)
        
        # Clean up uploaded file
        os.remove(upload_path)
        
        return {
            "status": "success",
            "data": {
                "image_name": filename,
                "detections": detections,
                "total_objects": len(detections),
                "annotated_image": output_filename
            },
            "message": f"Successfully detected {len(detections)} objects"
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Flask API health check endpoint
    """
    return jsonify({
        "status": "healthy", 
        "service": "AI Backend Flask API",
        "version": "1.0",
        "endpoints": ["/detect", "/api/detect", "/health", "/api/status"]
    })

@app.route('/api/status', methods=['GET'])
def api_status():
    """
    Alternative Flask API status endpoint
    """
    return {
        "service": "AI Backend",
        "status": "running",
        "model": "YOLOv8 Nano",
        "endpoints": {
            "detect": "/detect",
            "api_detect": "/api/detect",
            "health": "/health",
            "status": "/api/status"
        }
    }

@app.route('/api/info', methods=['GET'])
def api_info():
    """
    Flask API information endpoint
    """
    return jsonify({
        "service_name": "Object Detection AI Backend",
        "framework": "Flask",
        "model": "YOLOv8 Nano",
        "supported_formats": ["jpg", "jpeg", "png", "gif", "bmp"],
        "max_file_size": "16MB",
        "confidence_threshold": 0.5,
        "supported_classes": 80
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)