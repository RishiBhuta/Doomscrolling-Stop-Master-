#!/usr/bin/env python3
"""Test script to verify all imports work"""

try:
    import cv2
    print("✓ cv2 (OpenCV) imported successfully")
    
    import numpy as np
    print("✓ numpy imported successfully")
    
    import math
    print("✓ math imported successfully")
    
    import subprocess
    print("✓ subprocess imported successfully")
    
    import threading
    print("✓ threading imported successfully")
    
    import time
    print("✓ time imported successfully")
    
    # Test cascade loading
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    if face_cascade.empty():
        print("✗ Failed to load face cascade")
    else:
        print("✓ Face cascade loaded successfully")
    
    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_eye.xml'
    )
    if eye_cascade.empty():
        print("✗ Failed to load eye cascade")
    else:
        print("✓ Eye cascade loaded successfully")
    
    # Test video capture (device 1 - may not be available but we can try)
    print("\nTesting video capture on device 1...")
    cap = cv2.VideoCapture(1)
    if cap.isOpened():
        print("✓ Camera (device 1) opened successfully")
        cap.release()
    else:
        print("⚠ Camera (device 1) not available - try changing device number")
        print("  Available devices: 0 (default), 1, 2, etc.")
    
    print("\n" + "="*50)
    print("All imports successful! Script is ready to run.")
    print("="*50)
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
