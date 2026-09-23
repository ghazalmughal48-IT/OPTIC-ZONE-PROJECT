function getCookie(name) {
    let cookieValue = null;

    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');

        for (let cookie of cookies) {
            cookie = cookie.trim();

            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );
                break;
            }
        }
    }

    return cookieValue;
}
// ===== TRY ON FEATURE =====
const tryOnModal = document.getElementById('tryonModal');
const tryOnVideo = document.getElementById('tryonVideo');
const tryOnCanvas = document.getElementById('tryonCanvas');
const tryOnStatus = document.getElementById('tryonStatus');
const tryOnProductName = document.getElementById('tryonProductName');

let currentOverlayImage = null;
let currentStream = null;
let tryOnFaceMesh = null;
let tryOnRendererRunning = false;

function setTryOnStatus(message, isError = false) {
  if (!tryOnStatus) return;
  tryOnStatus.textContent = message;
  tryOnStatus.style.color = isError ? '#dc2626' : '#64748b';
}

function stopTryOnCamera() {
  if (currentStream) {
    currentStream.getTracks().forEach(track => track.stop());
    currentStream = null;
  }

  if (tryOnVideo) {
    tryOnVideo.srcObject = null;
  }

  tryOnRendererRunning = false;
}

function closeTryOn() {
  stopTryOnCamera();
  if (tryOnModal) {
    tryOnModal.classList.remove('open');
  }
  setTryOnStatus('Camera access required for live try-on.');
}

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error('Failed to load overlay image: ' + src));
    img.src = src;
  });
}

function drawGlassesOverlay(video, overlayImage, canvas) {
  if (!video || !overlayImage || !canvas) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  if (!tryOnFaceMesh || !tryOnFaceMesh.currentFace) return;

  const landmarks = tryOnFaceMesh.currentFace;
  const leftEye = landmarks[33];
  const rightEye = landmarks[263];

  if (!leftEye || !rightEye) return;

  const leftX = leftEye.x * canvas.width;
  const leftY = leftEye.y * canvas.height;
  const rightX = rightEye.x * canvas.width;
  const rightY = rightEye.y * canvas.height;

  const eyeDistance = Math.hypot(rightX - leftX, rightY - leftY);
  const width = eyeDistance * 1.9;
  const height = width * (overlayImage.height / overlayImage.width);
  const x = leftX - width * 0.25;
  const y = leftY - height * 0.5;

  ctx.save();
  ctx.drawImage(overlayImage, x, y, width, height);
  ctx.restore();
}

async function startTryOnCamera() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    setTryOnStatus('This browser does not support camera access.', true);
    return;
  }

  try {
    setTryOnStatus('Opening camera...');

    if (!tryOnVideo || !tryOnCanvas) {
      setTryOnStatus('Try-on UI is not ready.', true);
      return;
    }

    const stream = await navigator.mediaDevices.getUserMedia({
      video: {
        facingMode: 'user',
        width: { ideal: 1280 },
        height: { ideal: 720 }
      },
      audio: false
    });

    currentStream = stream;
    tryOnVideo.srcObject = stream;
    await tryOnVideo.play();

    tryOnCanvas.width = tryOnVideo.videoWidth || 640;
    tryOnCanvas.height = tryOnVideo.videoHeight || 480;

    if (!tryOnFaceMesh) {
      tryOnFaceMesh = {
        currentFace: null,
        model: null
      };
    }

    const faceMeshLib = window.FaceMesh;
    if (!faceMeshLib) {
      setTryOnStatus('Face detection library did not load. Refresh the page.', true);
      return;
    }

    if (!tryOnFaceMesh.model) {
      tryOnFaceMesh.model = new faceMeshLib({
        locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`
      });

      tryOnFaceMesh.model.setOptions({        maxNumFaces: 1,
        refineLandmarks: true,
        minDetectionConfidence: 0.5,
        minTrackingConfidence: 0.5
      });

      tryOnFaceMesh.model.onResults((results) => {
        if (!results.multiFaceLandmarks || !results.multiFaceLandmarks.length) {
          tryOnFaceMesh.currentFace = null;
          return;
        }

        tryOnFaceMesh.currentFace = results.multiFaceLandmarks[0];
      });
    }

    tryOnRendererRunning = true;
    const renderLoop = async () => {
      if (!tryOnRendererRunning) return;

      if (tryOnVideo.readyState >= 2) {
        tryOnCanvas.width = tryOnVideo.videoWidth || tryOnCanvas.width;
        tryOnCanvas.height = tryOnVideo.videoHeight || tryOnCanvas.height;

        if (tryOnFaceMesh.model) {
          await tryOnFaceMesh.model.send({ image: tryOnVideo });
        }
      }

      if (currentOverlayImage && tryOnVideo.readyState >= 2) {
        drawGlassesOverlay(tryOnVideo, currentOverlayImage, tryOnCanvas);
      } else {
        const ctx = tryOnCanvas.getContext('2d');
        ctx.clearRect(0, 0, tryOnCanvas.width, tryOnCanvas.height);
        ctx.fillStyle = '#111';
        ctx.fillRect(0, 0, tryOnCanvas.width, tryOnCanvas.height);
      }

      requestAnimationFrame(renderLoop);
    };

    requestAnimationFrame(renderLoop);
    setTryOnStatus('Camera live. Move your face into frame.');
  } catch (error) {
    console.error('TRY_ON_CAMERA_ERROR:', error);
    setTryOnStatus('Camera permission denied or unavailable on this device.', true);
  }
}

async function openTryOn(productName, imageUrl) {
  if (!tryOnModal) return;

  tryOnModal.classList.add('open');
  tryOnProductName.textContent = 'Trying: ' + productName;
  currentOverlayImage = await loadImage(imageUrl).catch(() => null);

  if (!currentOverlayImage) {
    setTryOnStatus('Overlay image could not be loaded.', true);
    return;
  }

  await startTryOnCamera();
}

if (tryOnModal) {
  tryOnModal.addEventListener('click', function(event) {
    if (event.target === this) {
      closeTryOn();
    }
  });
}

window.addEventListener('beforeunload', stopTryOnCamera);
