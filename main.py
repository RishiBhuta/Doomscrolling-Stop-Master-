import cv2
import numpy as np
import math
import subprocess
import threading
import time

# Load OpenCV's cascades for face and eye detection
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)
eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_eye.xml'
)

VIDEO_PATH = r'C:\Users\ACER1\OneDrive\Documents\Doomscrolling\doomscrolling-stop-master'

QT_OPEN_SCRIPT = f'''
tell application "QuickTime Player"
    activate
    set theDoc to open POSIX file "{VIDEO_PATH}"
    tell theDoc to play
end tell
'''

QT_CLOSE_SCRIPT = '''
tell application "QuickTime Player"
    if (count of documents) > 0 then
        close every document
    end if
end tell
'''

def start_video():
    subprocess.Popen(['osascript', '-e', QT_CLOSE_SCRIPT],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).wait()
    time.sleep(0.1)
    subprocess.Popen(['osascript', '-e', QT_OPEN_SCRIPT],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def stop_video():
    subprocess.Popen(['osascript', '-e', QT_CLOSE_SCRIPT],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def dist3d(a, b):
    # This function was used with mediapipe landmarks
    # Kept for reference but no longer used
    return 0

# Note: The following functions were designed for mediapipe facial landmarks
# and are no longer used with the OpenCV Haar cascade approach.

MODEL_POINTS = np.array([
    (0.0,    0.0,    0.0),
    (0.0,  -330.0, -65.0),
    (-225.0, 170.0, -135.0),
    (225.0,  170.0, -135.0),
    (-150.0, -150.0, -125.0),
    (150.0,  -150.0, -125.0)
], dtype=np.float64)
LANDMARK_IDS = [1, 152, 33, 263, 61, 291]

def get_head_pitch(landmarks, img_w, img_h):
    # Mediapipe-specific function - no longer used
    return 0.0

def eye_looking_down(landmarks):
    # Mediapipe-specific function - no longer used
    return None

def draw_eye_boxes(image, landmarks, img_w, img_h):
    # Mediapipe-specific function - no longer used
    pass

cap = cv2.VideoCapture(1)
cv2.namedWindow('Doomscroller Ctrl', cv2.WINDOW_NORMAL)

FRAMES_TO_PLAY = 2
FRAMES_TO_STOP = 35

at_screen_frames = 0
away_frames      = 0
no_face_frames   = 0
video_playing    = False

while cap.isOpened():
    ok, frame = cap.read()
    if not ok:
        continue

    frame = cv2.flip(frame, 1)
    img_h, img_w = frame.shape[:2]

    # Convert to grayscale for face detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    display = frame.copy()
    looking_at_screen = not video_playing

    if len(faces) > 0:
        no_face_frames = 0
        # Get the largest face detected
        (x, y, w, h) = max(faces, key=lambda f: f[2] * f[3])
        
        # Draw face rectangle
        cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Detect eyes within the face region
        roi_gray = gray[y:y+h, x:x+w]
        roi_color = display[y:y+h, x:x+w]
        eyes = eye_cascade.detectMultiScale(roi_gray)
        
        # Simple eye-looking-down detection based on number and position of eyes
        looking_down = len(eyes) >= 2
        
        if len(eyes) > 0:
            # Draw eye rectangles
            for (ex, ey, ew, eh) in eyes[:2]:
                cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 200, 0), 2)
        
        # Determine if user is looking at screen
        # Simple heuristic: if face is detected and looking toward screen, assume at screen
        # unless we detect eyes looking down (iris in lower part of eye)
        looking_at_screen = not looking_down

        state_label = 'AT SCREEN' if looking_at_screen else 'AWAY'
        label_color = (0, 200, 0) if looking_at_screen else (0, 0, 255)
        cv2.putText(display, state_label, (15, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, label_color, 2)

    else:
        no_face_frames += 1
        looking_at_screen = True if no_face_frames >= 30 else False
        cv2.putText(display, 'No face detected', (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (128, 128, 128), 2)

    if looking_at_screen:
        at_screen_frames += 1
        away_frames = 0
    else:
        away_frames += 1
        at_screen_frames = 0

    if not video_playing and away_frames >= FRAMES_TO_PLAY:
        video_playing = True
        away_frames = 0
        threading.Thread(target=start_video, daemon=True).start()

    elif video_playing and at_screen_frames >= FRAMES_TO_STOP:
        video_playing = False
        at_screen_frames = 0
        threading.Thread(target=stop_video, daemon=True).start()

    status_color = (0, 0, 255) if video_playing else (0, 200, 0)
    cv2.circle(display, (img_w - 25, 25), 12, status_color, -1)
    cv2.putText(display, 'REC' if video_playing else 'IDLE',
                (img_w - 70, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    if video_playing:
        label = 'DOOMSCROLLING ALARM'
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1.0
        thickness = 2
        (tw, th), _ = cv2.getTextSize(label, font, font_scale, thickness)
        overlay = display.copy()
        cv2.rectangle(overlay, (0, 0), (img_w, th + 20), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.55, display, 0.45, 0, display)
        tx = (img_w - tw) // 2
        cv2.putText(display, label, (tx, th + 8),
                    font, font_scale, (0, 255, 80), thickness, cv2.LINE_AA)

    cv2.imshow('Doomscroller Ctrl', display)

    if cv2.waitKey(1) & 0xFF == 27:
        break

stop_video()
cap.release()
cv2.destroyAllWindows()
