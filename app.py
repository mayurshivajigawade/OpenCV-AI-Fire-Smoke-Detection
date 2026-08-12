import base64
import os
import cv2
import numpy as np
from flask import Flask, render_template, request
from fire_detector import detect

app = Flask(__name__)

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

# 3. Video Frame / Browser Webcam Detection
@app.route('/detect_video_frame', methods=['POST'])
def detect_video_frame():
    file = request.files.get('file')
    sensitivity = float(request.form.get('sensitivity', 0.5))
    img_data, stats = process_upload(file, sensitivity)

    if not img_data:
        return {'error': 'Invalid video frame'}, 400
    return {'success': True, 'image': img_data, 'stats': stats}

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"Fire Detection App running on http://0.0.0.0:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
