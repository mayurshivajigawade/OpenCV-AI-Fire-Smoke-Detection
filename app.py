import base64
import cv2
import numpy as np
from flask import Flask, render_template, request, Response
from fire_detector import detect

app = Flask(__name__)
camera = None

def get_camera():
    """Opens webcam if not already open."""
    global camera
    if camera is None or not camera.isOpened():
        camera = cv2.VideoCapture(0)
    return camera

def release_camera():
    """Safely closes the webcam."""
    global camera
    if camera is not None:
        camera.release()
        camera = None

def process_upload(file, sensitivity):
    """Helper: Reads uploaded image/frame, runs fire detection, and returns base64 image."""
    if not file or file.filename == '':
        return None, None

    file_bytes = np.frombuffer(file.read(), np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if image is None:
        return None, None

    # Run detection function
    processed_image, stats = detect(image, sensitivity=sensitivity)
    
    # Convert processed frame to Base64 string for HTML display
    _, buffer = cv2.imencode('.jpg', processed_image)
    jpg_base64 = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{jpg_base64}", stats

# 1. Main Page
@app.route('/')
def index():
    return render_template('index.html')

# 2. Image Fire Detection
@app.route('/detect_image', methods=['POST'])
def detect_image():
    file = request.files.get('file')
    sensitivity = float(request.form.get('sensitivity', 0.5))
    img_data, stats = process_upload(file, sensitivity)

    if not img_data:
        return {'error': 'Invalid image file'}, 400
    return {'success': True, 'image': img_data, 'stats': stats}

# 3. Video Frame Fire Detection
@app.route('/detect_video_frame', methods=['POST'])
def detect_video_frame():
    file = request.files.get('file')
    sensitivity = float(request.form.get('sensitivity', 0.5))
    img_data, stats = process_upload(file, sensitivity)

    if not img_data:
        return {'error': 'Invalid video frame'}, 400
    return {'success': True, 'image': img_data, 'stats': stats}

# 4. Live Webcam Stream Generator
def stream_frames(sensitivity):
    cam = get_camera()
    while True:
        success, frame = cam.read()
        if not success:
            break
        processed, _ = detect(frame, sensitivity=sensitivity)
        _, buffer = cv2.imencode('.jpg', processed)
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/video_feed')
def video_feed():
    sensitivity = float(request.args.get('sensitivity', 0.5))
    return Response(stream_frames(sensitivity), mimetype='multipart/x-mixed-replace; boundary=frame')

# 5. Stop Webcam Stream
@app.route('/stop_webcam', methods=['POST'])
def stop_webcam():
    release_camera()
    return {'success': True}

if __name__ == '__main__':
    print("Fire Detection App running on http://127.0.0.1:5000")
    app.run(debug=True)



