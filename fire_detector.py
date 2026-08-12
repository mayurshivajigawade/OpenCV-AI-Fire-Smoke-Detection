import cv2
import numpy as np
import time

def detect(frame, sensitivity=0.5):
    """
    Simple OpenCV Fire Detection Function.
    
    Steps:
      1. Convert image from BGR to HSV color space.
      2. Smooth image using Gaussian Blur to remove pixel noise.
      3. Create color mask for fire colors (Yellow, Orange, Red).
      4. Find contours (fire shapes) in the mask.
      5. Draw bounding boxes around detected fire and calculate metrics.
    """
    # Return default empty stats if frame is invalid
    if frame is None:
        return None, {
            "fire_detected": False,
            "flame_count": 0,
            "max_confidence": 0.0,
            "status": "Error",
            "fps": 0.0
        }

    start_time = time.time()
    annotated = frame.copy()
    height, width = frame.shape[:2]

    # --- STEP 1: Convert BGR to HSV Color Space ---
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # --- STEP 2: Smooth Image to Reduce Noise ---
    blurred = cv2.GaussianBlur(hsv, (15, 15), 0)

    # --- STEP 3: Define Fire Color Range (HSV) ---
    # Saturation & Value thresholds adjusted by sensitivity (0.1 to 1.0)
    sat_min = max(30, int(100 - sensitivity * 50))
    val_min = max(100, int(200 - sensitivity * 80))

    # Fire color range 1: Yellow / Orange (Hue: 0 - 25)
    lower_fire1 = np.array([0, sat_min, val_min], dtype=np.uint8)
    upper_fire1 = np.array([25, 255, 255], dtype=np.uint8)

    # Fire color range 2: Deep Red / Flame (Hue: 165 - 180)
    lower_fire2 = np.array([165, sat_min, val_min], dtype=np.uint8)
    upper_fire2 = np.array([180, 255, 255], dtype=np.uint8)

    # Create binary masks for both color ranges and combine them
    mask1 = cv2.inRange(blurred, lower_fire1, upper_fire1)
    mask2 = cv2.inRange(blurred, lower_fire2, upper_fire2)
    fire_mask = cv2.bitwise_or(mask1, mask2)

    # Clean up small noise dots using Morphological operations
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9))
    fire_mask = cv2.morphologyEx(fire_mask, cv2.MORPH_OPEN, kernel)
    fire_mask = cv2.dilate(fire_mask, kernel, iterations=2)

    # --- STEP 4: Find Contours (Fire Shapes) ---
    contours, _ = cv2.findContours(fire_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    flame_count = 0
    max_confidence = 0.0

    # --- STEP 5: Draw Bounding Boxes and Labels ---
    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        # Filter out tiny non-fire noise spots (minimum 300 pixels)
        if area > 300:
            flame_count += 1
            x, y, w, h = cv2.boundingRect(cnt)

            # Simple confidence score based on flame size and brightness
            frame_area = width * height
            area_percentage = (area / frame_area) * 100
            confidence = round(min(99.9, max(50.0, 50.0 + area_percentage * 10)), 1)
            
            if confidence > max_confidence:
                max_confidence = confidence

            # Draw bright red rectangle box around detected fire
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 0, 255), 2)
            
            # Draw label box above the rectangle
            label = f"FIRE {confidence}%"
            cv2.putText(annotated, label, (x, max(20, y - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)

    # Summary metrics
    fire_detected = flame_count > 0
    proc_time = (time.time() - start_time) * 1000
    fps = round(1000.0 / proc_time, 1) if proc_time > 0 else 60.0

    stats = {
        "fire_detected": fire_detected,
        "flame_count": flame_count,
        "max_confidence": max_confidence if fire_detected else 0.0,
        "status": "FIRE ALERT" if fire_detected else "Ready",
        "fps": fps,
        "proc_time_ms": round(proc_time, 1)
    }

    return annotated, stats

