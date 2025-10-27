#!/usr/bin/env python3
"""
Test script for the Object Detection Microservice
"""

import requests
import time
import os
import json

def test_ai_backend():
    """Test AI backend health and detection"""
    print("Testing AI Backend...")
    
    # Test health endpoint
    try:
        response = requests.get("http://localhost:5000/health", timeout=5)
        if response.status_code == 200:
            print("✅ AI Backend health check passed")
        else:
            print("❌ AI Backend health check failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ AI Backend not accessible: {e}")
        return False
    
    return True

def test_ui_backend():
    """Test UI backend health"""
    print("Testing UI Backend...")
    
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ UI Backend health check passed")
        else:
            print("❌ UI Backend health check failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ UI Backend not accessible: {e}")
        return False
    
    return True

def test_flask_api_endpoints():
    """Test Flask API status and info endpoints"""
    print("Testing Flask API Endpoints...")
    
    endpoints_to_test = [
        ("http://localhost:5000/api/status", "AI Backend Status"),
        ("http://localhost:5000/api/info", "AI Backend Info"),
        ("http://localhost:8000/api/status", "UI Backend Status"),
        ("http://localhost:8000/api/info", "UI Backend Info")
    ]
    
    passed = 0
    total = len(endpoints_to_test)
    
    for url, description in endpoints_to_test:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {description} endpoint working")
                passed += 1
            else:
                print(f"❌ {description} endpoint failed: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {description} endpoint error: {e}")
    
    print(f"   Flask API endpoints: {passed}/{total} working")
    return passed == total

def test_image_detection():
    """Test Flask API image detection functionality"""
    print("Testing Flask API Image Detection...")
    
    # Create a simple test image (1x1 pixel)
    from PIL import Image
    import io
    
    # Create a small test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    try:
        # Test main Flask API endpoint
        files = {'image': ('test.jpg', img_bytes, 'image/jpeg')}
        response = requests.post("http://localhost:5000/detect", files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Main Flask API detection test passed")
                print(f"   Detected {result['results']['total_objects']} objects")
                
                # Test alternative Flask API endpoint
                img_bytes.seek(0)  # Reset file pointer
                files = {'image': ('test2.jpg', img_bytes, 'image/jpeg')}
                response2 = requests.post("http://localhost:5000/api/detect", files=files, timeout=30)
                
                if response2.status_code == 200:
                    result2 = response2.json()
                    if result2.get('status') == 'success':
                        print("✅ Alternative Flask API detection test passed")
                        print(f"   Detected {result2['data']['total_objects']} objects")
                        return True
                    else:
                        print(f"❌ Alternative Flask API detection failed: {result2.get('message')}")
                        return False
                else:
                    print(f"❌ Alternative Flask API request failed: {response2.status_code}")
                    return False
            else:
                print(f"❌ Main Flask API detection failed: {result.get('error')}")
                return False
        else:
            print(f"❌ Main Flask API request failed: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Flask API detection test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Object Detection Microservice Tests\n")
    
    # Wait for services to start
    print("⏳ Waiting for services to start...")
    time.sleep(5)
    
    tests = [
        test_ai_backend,
        test_ui_backend,
        test_flask_api_endpoints,
        test_image_detection
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The microservice is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the service logs.")

if __name__ == "__main__":
    main()