import cv2
import mediapipe as mp
import serial
import time
import math

# 1. SET YOUR CORRECT COM PORT HERE
ESP32_PORT = "COM5" 

try:
    esp32 = serial.Serial(port=ESP32_PORT, baudrate=115200, timeout=0.05)
    time.sleep(2)
    print("Connected successfully!")
except:
    print(f"Could not open port {ESP32_PORT}. Check connection.")
    exit()

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# Smooth tracking variables
current_brightness_pct = 0
system_locked = False
last_send_time = time.time()

while cap.isOpened():
    success, img = cap.read()
    if not success: continue

    img = cv2.flip(img, 1)
    h, w, c = img.shape # Get dynamic webcam width and height
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    status_text = "No Hand Detected"
    status_color = (0, 165, 255) # Orange

    # Always draw the top status bar background dynamically scaled to window width
    cv2.rectangle(img, (0, 0), (w, 60), (30, 30, 30), -1)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            thumb_tip = hand_landmarks.landmark[4]
            index_tip = hand_landmarks.landmark[8]
            middle_tip = hand_landmarks.landmark[12]
            ring_tip = hand_landmarks.landmark[16]
            pinky_tip = hand_landmarks.landmark[20]

            # Toggle Lock / Unlock State
            if middle_tip.y < hand_landmarks.landmark[10].y and ring_tip.y > hand_landmarks.landmark[14].y:
                system_locked = True
            elif pinky_tip.y < hand_landmarks.landmark[18].y: 
                system_locked = False

            if system_locked:
                status_text = "SYSTEM LOCKED"
                status_color = (0, 0, 255) # Red
            else:
                status_text = "TRACKING ACTIVE"
                status_color = (0, 255, 0) # Green

                # Calculate distance between thumb and index finger
                dx = (thumb_tip.x - index_tip.x) * w
                dy = (thumb_tip.y - index_tip.y) * h
                pixel_distance = math.sqrt(dx**2 + dy**2)

                # Map realistic distance (20 to 180 pixels) to 0-100%
                current_brightness_pct = int(((pixel_distance - 20) / 160) * 100)
                current_brightness_pct = max(0, min(100, current_brightness_pct))

                pwm_value = int((current_brightness_pct / 100) * 255)

                if time.time() - last_send_time > 0.05:
                    esp32.write(f"{pwm_value}\n".encode())
                    last_send_time = time.time()

            # Draw visual connection line between fingertips
            cv2.line(img, (int(thumb_tip.x*w), int(thumb_tip.y*h)), 
                     (int(index_tip.x*w), int(index_tip.y*h)), (255, 0, 255), 3)

    # Print mode status text in the top bar
    cv2.putText(img, f"MODE: {status_text}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)
    
    # --- FIXED SLIDEBAR DRAWING LOGIC ---
    # The slider coordinates are now calculated dynamically relative to your screen size
    bar_x1, bar_x2 = 40, 70
    bar_y1 = 100
    bar_y2 = h - 60 # Places the bottom of the bar 60 pixels above the window bottom
    
    # Draw background track slider
    cv2.rectangle(img, (bar_x1, bar_y1), (bar_x2, bar_y2), (50, 50, 50), -1) 
    
    # Draw filled level color slider
    fill_level = int(bar_y2 - ((current_brightness_pct / 100) * (bar_y2 - bar_y1)))
    cv2.rectangle(img, (bar_x1, fill_level), (bar_x2, bar_y2), (255, 255, 0), -1) 
    
    # Text percentage indicator above the slider box
    cv2.putText(img, f"{current_brightness_pct}%", (bar_x1 - 10, bar_y1 - 15), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

    cv2.imshow("Smart Gesture Automation Engine", img)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
esp32.close()
cv2.destroyAllWindows()