import os
import requests
from flask import Flask, request, jsonify, render_template, send_file, url_for, redirect
from werkzeug.utils import secure_filename
import json
from datetime import datetime

app = Flask(__name__)

# Configuration
AI_BACKEND_URL = os.getenv('AI_BACKEND_URL', 'http://localhost:5000')

# Get the parent directory (project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.getenv('UPLOAD_DIR', os.path.join(BASE_DIR, 'uploads'))
OUTPUT_FOLDER = os.getenv('OUTPUT_DIR', os.path.join(BASE_DIR, 'outputs'))

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Create directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
print(f"UI Backend initialized - Output directory: {OUTPUT_FOLDER}")

# Flask configuration
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SECRET_KEY'] = 'your-secret-key-here'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """
    Main page with file upload interface
    """
    return render_template('index.html')

@app.route('/status')
def status_page():
    """
    Flask API status page
    """
    return render_template('status.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Flask API endpoint to handle file upload and send to AI backend for processing
    """
    try:
        if 'file' not in request.files:
            return jsonify({
                "status": "error",
                "message": "No file provided",
                "timestamp": datetime.now().isoformat()
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                "status": "error", 
                "message": "No file selected",
                "timestamp": datetime.now().isoformat()
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "status": "error",
                "message": "Invalid file type. Please upload an image file.",
                "supported_formats": list(ALLOWED_EXTENSIONS),
                "timestamp": datetime.now().isoformat()
            }), 400
        
        # Send file to AI backend using Flask API
        files = {'image': file}
        
        try:
            # Try the main Flask API endpoint first
            response = requests.post(f"{AI_BACKEND_URL}/detect", files=files, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('success'):
                return jsonify({
                    "success": True,
                    "message": result.get('message'),
                    "results": result.get('results'),
                    "download_url": f"/download/{result['results']['annotated_image']}",
                    "timestamp": datetime.now().isoformat()
                })
            else:
                return jsonify({
                    "status": "error",
                    "message": result.get('error', 'Unknown error'),
                    "timestamp": datetime.now().isoformat()
                }), 500
                
        except requests.exceptions.RequestException as e:
            return jsonify({
                "status": "error",
                "message": f"Failed to connect to AI backend: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }), 500
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/api/upload', methods=['POST'])
def api_upload_file():
    """
    Alternative Flask API endpoint for file upload
    """
    try:
        if 'file' not in request.files:
            return {
                "error": True,
                "message": "No file provided",
                "code": 400
            }, 400
        
        file = request.files['file']
        if file.filename == '':
            return {
                "error": True,
                "message": "No file selected", 
                "code": 400
            }, 400
        
        if not allowed_file(file.filename):
            return {
                "error": True,
                "message": "Invalid file type",
                "supported_formats": list(ALLOWED_EXTENSIONS),
                "code": 400
            }, 400
        
        # Send file to AI backend
        files = {'image': file}
        
        try:
            response = requests.post(f"{AI_BACKEND_URL}/api/detect", files=files, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('status') == 'success':
                return {
                    "error": False,
                    "message": result.get('message'),
                    "data": result.get('data'),
                    "download_url": f"/api/download/{result['data']['annotated_image']}"
                }
            else:
                return {
                    "error": True,
                    "message": result.get('message', 'Unknown error'),
                    "code": 500
                }, 500
                
        except requests.exceptions.RequestException as e:
            return {
                "error": True,
                "message": f"Failed to connect to AI backend: {str(e)}",
                "code": 500
            }, 500
        
    except Exception as e:
        return {
            "error": True,
            "message": str(e),
            "code": 500
        }, 500

@app.route('/download/<filename>')
def download_file(filename):
    """
    Download processed image with bounding boxes
    """
    try:
        import logging
        logging.basicConfig(level=logging.INFO)
        
        # Secure the filename
        filename = secure_filename(filename)
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        
        # Debug logging
        logging.info(f"Attempting to download file: {filename}")
        logging.info(f"OUTPUT_FOLDER: {OUTPUT_FOLDER}")
        logging.info(f"File path: {file_path}")
        logging.info(f"Absolute file path: {os.path.abspath(file_path)}")
        logging.info(f"File exists: {os.path.exists(file_path)}")
        
        # Check if OUTPUT_FOLDER exists and list files
        if os.path.exists(OUTPUT_FOLDER):
            logging.info(f"OUTPUT_FOLDER exists. Contents: {os.listdir(OUTPUT_FOLDER)}")
        else:
            logging.error(f"OUTPUT_FOLDER does not exist: {OUTPUT_FOLDER}")
        
        if os.path.exists(file_path):
            logging.info(f"File found! Returning file: {file_path}")
            return send_file(file_path, as_attachment=True, download_name=filename)
        else:
            # List available files for debugging
            available_files = os.listdir(OUTPUT_FOLDER) if os.path.exists(OUTPUT_FOLDER) else []
            logging.error(f"File not found. Available files in {OUTPUT_FOLDER}: {available_files}")
            return jsonify({
                "error": f"File not found: {filename}",
                "requested_file": filename,
                "output_folder": OUTPUT_FOLDER,
                "available_files": available_files
            }), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/results/<filename>')
def get_results(filename):
    """
    Get JSON results for a processed image
    """
    try:
        json_filename = f"results_{filename.split('.')[0]}.json"
        json_path = os.path.join(OUTPUT_FOLDER, json_filename)
        
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                results = json.load(f)
            return jsonify(results)
        else:
            return jsonify({"error": "Results not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Flask API health check endpoint
    """
    return jsonify({
        "status": "healthy", 
        "service": "UI Backend Flask API",
        "version": "1.0",
        "endpoints": ["/", "/upload", "/api/upload", "/download", "/api/download", "/health", "/api/status"]
    })

@app.route('/api/status', methods=['GET'])
def api_status():
    """
    Alternative Flask API status endpoint
    """
    return {
        "service": "UI Backend",
        "status": "running",
        "framework": "Flask",
        "ai_backend_url": AI_BACKEND_URL,
        "endpoints": {
            "main": "/",
            "upload": "/upload",
            "api_upload": "/api/upload",
            "download": "/download",
            "api_download": "/api/download",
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
        "service_name": "Object Detection UI Backend",
        "framework": "Flask",
        "ai_backend_url": AI_BACKEND_URL,
        "supported_formats": list(ALLOWED_EXTENSIONS),
        "max_file_size": "16MB",
        "upload_endpoints": ["/upload", "/api/upload"],
        "download_endpoints": ["/download", "/api/download"]
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)