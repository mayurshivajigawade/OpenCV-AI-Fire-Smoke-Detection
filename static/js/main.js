// --- 1. TAB SWITCHING ---
function switchTab(source) {
    document.querySelectorAll('.nav-btn, .workspace-section').forEach(el => el.classList.remove('active'));
    document.getElementById(`nav-${source}`).classList.add('active');
    document.getElementById(`workspace-${source}`).classList.add('active');
    
    if (source !== 'webcam') stopWebcam();
}

// --- 2. UPDATE METRICS & ALERT ---
function updateMetrics(stats) {
    document.getElementById('metric-flames').textContent = stats.flame_count || 0;
    document.getElementById('metric-confidence').textContent = stats.max_confidence ? `${stats.max_confidence}%` : '0.0%';
    document.getElementById('metric-fps').textContent = stats.fps ? `${stats.fps} FPS` : 'N/A';

    const isFire = Boolean(stats.fire_detected);
    const statusEl = document.getElementById('metric-status');
    statusEl.className = `metric-value ${isFire ? 'badge-alert' : 'badge-ready'}`;
    statusEl.innerHTML = `<span class="status-dot"></span> ${isFire ? 'FIRE ALERT' : 'Ready'}`;
    
    document.getElementById('fire-alert-banner').classList.toggle('hidden', !isFire);

    const alarm = document.getElementById('alarm-sound');
    if (isFire && document.getElementById('alarm-toggle').checked) {
        alarm.play().catch(() => {});
    } else {
        alarm.pause();
        alarm.currentTime = 0;
    }
}

// --- 3. IMAGE UPLOAD ---
async function uploadImage(file) {
    if (!file) return;
    const sensitivity = document.getElementById('sensitivity-slider').value / 100;
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('sensitivity', sensitivity);

    const res = await fetch('/detect_image', { method: 'POST', body: formData });
    const data = await res.json();

    if (data.success) {
        document.getElementById('image-result').src = data.image;
        document.getElementById('image-dropzone').classList.add('hidden');
        document.getElementById('image-result-wrapper').classList.remove('hidden');
        updateMetrics(data.stats);
    }
}

function resetImageUpload() {
    document.getElementById('image-result-wrapper').classList.add('hidden');
    document.getElementById('image-dropzone').classList.remove('hidden');
    document.getElementById('image-input').value = '';
    updateMetrics({ flame_count: 0, max_confidence: 0, fire_detected: false });
}

// --- 4. VIDEO FILE STREAMING ---
let videoTimer = null;

function processVideoFile(file) {
    if (!file) return;
    const video = document.getElementById('video-element');
    video.src = URL.createObjectURL(file);
    
    document.getElementById('video-dropzone').classList.add('hidden');
    document.getElementById('video-workspace').classList.remove('hidden');
    video.play();

    if (videoTimer) clearInterval(videoTimer);
    
    const canvas = document.getElementById('video-canvas');
    const ctx = canvas.getContext('2d');

    videoTimer = setInterval(() => {
        if (video.paused || video.ended) return;
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 360;
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        canvas.toBlob(async (blob) => {
            const sensitivity = document.getElementById('sensitivity-slider').value / 100;
            const formData = new FormData();
            formData.append('file', blob, 'frame.jpg');
            formData.append('sensitivity', sensitivity);

            const res = await fetch('/detect_video_frame', { method: 'POST', body: formData });
            const data = await res.json();
            if (data.success) updateMetrics(data.stats);
        }, 'image/jpeg', 0.8);
    }, 300);
}

// --- 5. WEBCAM STREAMING (BROWSER CAMERA) ---
let webcamStream = null;
let webcamTimer = null;
let isProcessingWebcamFrame = false;

async function startWebcam() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: "user" }
        });
        webcamStream = stream;
        const video = document.getElementById('webcam-video');
        video.srcObject = stream;
        await video.play();

        document.getElementById('webcam-placeholder').classList.add('hidden');
        document.getElementById('webcam-stream').classList.remove('hidden');
        document.getElementById('btn-start-webcam').classList.add('hidden');
        document.getElementById('btn-stop-webcam').classList.remove('hidden');

        if (webcamTimer) clearInterval(webcamTimer);

        const canvas = document.getElementById('webcam-canvas');
        const ctx = canvas.getContext('2d');

        webcamTimer = setInterval(() => {
            if (!webcamStream || video.paused || video.ended || isProcessingWebcamFrame) return;

            canvas.width = video.videoWidth || 640;
            canvas.height = video.videoHeight || 480;
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

            isProcessingWebcamFrame = true;

            canvas.toBlob(async (blob) => {
                if (!blob || !webcamStream) {
                    isProcessingWebcamFrame = false;
                    return;
                }
                const sensitivity = document.getElementById('sensitivity-slider').value / 100;
                const formData = new FormData();
                formData.append('file', blob, 'webcam_frame.jpg');
                formData.append('sensitivity', sensitivity);

                try {
                    const res = await fetch('/detect_video_frame', { method: 'POST', body: formData });
                    const data = await res.json();
                    if (data.success && webcamStream) {
                        document.getElementById('webcam-stream').src = data.image;
                        updateMetrics(data.stats);
                    }
                } catch (err) {
                    console.error("Webcam frame processing error:", err);
                } finally {
                    isProcessingWebcamFrame = false;
                }
            }, 'image/jpeg', 0.75);
        }, 250);

    } catch (err) {
        alert("Unable to access browser camera. Please allow camera permissions in your browser.");
        console.error("Browser camera error:", err);
    }
}

function stopWebcam() {
    if (webcamTimer) {
        clearInterval(webcamTimer);
        webcamTimer = null;
    }

    if (webcamStream) {
        webcamStream.getTracks().forEach(track => track.stop());
        webcamStream = null;
    }

    const video = document.getElementById('webcam-video');
    if (video) video.srcObject = null;

    document.getElementById('webcam-stream').src = '';
    document.getElementById('webcam-stream').classList.add('hidden');
    document.getElementById('webcam-placeholder').classList.remove('hidden');
    document.getElementById('btn-stop-webcam').classList.add('hidden');
    document.getElementById('btn-start-webcam').classList.remove('hidden');

    updateMetrics({ flame_count: 0, max_confidence: 0, fire_detected: false });
}

// --- INITIAL EVENT LISTENERS ---
document.addEventListener('DOMContentLoaded', () => {
    // Navigation tabs
    document.getElementById('nav-image').onclick = () => switchTab('image');
    document.getElementById('nav-video').onclick = () => switchTab('video');
    document.getElementById('nav-webcam').onclick = () => switchTab('webcam');

    // Sensitivity slider text update
    document.getElementById('sensitivity-slider').oninput = (e) => {
        document.getElementById('sensitivity-value').textContent = `${e.target.value}%`;
    };

    // File input handlers
    document.getElementById('image-input').onchange = (e) => uploadImage(e.target.files[0]);
    document.getElementById('btn-reupload').onclick = resetImageUpload;
    document.getElementById('video-input').onchange = (e) => processVideoFile(e.target.files[0]);

    // Drag and drop for image
    const dropzone = document.getElementById('image-dropzone');
    dropzone.ondragover = (e) => e.preventDefault();
    dropzone.ondrop = (e) => {
        e.preventDefault();
        uploadImage(e.dataTransfer.files[0]);
    };

    // Webcam buttons
    document.getElementById('btn-start-webcam').onclick = startWebcam;
    document.getElementById('btn-stop-webcam').onclick = stopWebcam;
});


