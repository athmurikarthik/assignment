#!/usr/bin/env python3
"""
Simple local test script for object detection
Run this to test without Docker
"""

import requests
import os
import json

# Test image upload to AI backend
def test_detection():
    # Check if there are any images in the downloads folder
    downloads_path = r"C:\Users\SSKL\Downloads"
    
    # Look for image files
    image_files = []
    if os.path.exists(downloads_path):
        for file in os.listdir(downloads_path):
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
                image_files.append(os.path.join(downloads_path, file))
    
    if not image_files:
        print("No image files found in Downloads folder")
        print("Please add an image file to test")
        return
    
    # Use the first image found
    test_image = image_files[0]
    print(f"Testing with image: {test_image}")
    
    # Try to send to AI backend
    try:
        with open(test_image, 'rb') as f:
            files = {'image': (os.path.basename(test_image), f, 'image/jpeg')}
            response = requests.post('http://localhost:5000/detect', files=files, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ Detection successful!")
            print(f"Detected {result['results']['total_objects']} objects")
            
            # List detected objects
            for obj in result['results']['detections']:
                print(f"  - {obj['class']}: {obj['confidence']:.2%}")
            
            # Check for the annotated image
            annotated_file = result['results']['annotated_image']
            print(f"\n📁 Annotated image should be saved as: {annotated_file}")
            
            # Check if file exists in outputs directory
            if os.path.exists(os.path.join('outputs', annotated_file)):
                print("✅ Annotated image found in outputs folder!")
            else:
                print("❌ Annotated image NOT found in outputs folder")
                print("Available files in outputs:")
                if os.path.exists('outputs'):
                    for file in os.listdir('outputs'):
                        print(f"  - {file}")
            
            return result
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(response.text)
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to AI backend on http://localhost:5000")
        print("Make sure the AI backend is running:")
        print("  cd ai_backend && python app.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    print("🔍 Testing Object Detection Service\n")
    print("=" * 50)
    test_detection()