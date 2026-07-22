guardProtectedPage();

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const camStatus = document.getElementById("cam-status");
const captureBtn = document.getElementById("capture-btn");
const retakeBtn = document.getElementById("retake-btn");
const submitBtn = document.getElementById("submit-btn");
const scanLine = document.getElementById("scan-line");

let capturedImageBase64 = null;
let stream = null;

async function startCamera() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    camStatus.textContent =
      "Camera isn't available here. On a phone, the site must be served over HTTPS (or opened as localhost) for camera access to work.";
    camStatus.classList.add("error");
    return;
  }

  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
    video.srcObject = stream;
    camStatus.textContent = "Position your face in the frame, then capture.";
    scanLine.style.display = "block";
  } catch (err) {
    if (err.name === "NotAllowedError") {
      camStatus.textContent = "Camera access denied. Allow camera permission for this site in your browser settings and reload.";
    } else if (err.name === "NotFoundError") {
      camStatus.textContent = "No camera found on this device.";
    } else {
      camStatus.textContent = "Couldn't start the camera: " + err.message;
    }
    camStatus.classList.add("error");
  }
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }
}

captureBtn.addEventListener("click", () => {
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext("2d").drawImage(video, 0, 0);
  capturedImageBase64 = canvas.toDataURL("image/jpeg", 0.9);

  video.style.display = "none";
  canvas.style.display = "block";
  scanLine.style.display = "none";
  captureBtn.style.display = "none";
  retakeBtn.style.display = "inline-flex";
  camStatus.textContent = "Photo captured. Fill in the details and submit.";
  camStatus.classList.remove("error");

  submitBtn.disabled = false;
  submitBtn.textContent = "Register student";
});

retakeBtn.addEventListener("click", () => {
  capturedImageBase64 = null;
  video.style.display = "block";
  canvas.style.display = "none";
  scanLine.style.display = "block";
  captureBtn.style.display = "inline-flex";
  retakeBtn.style.display = "none";
  camStatus.textContent = "Position your face in the frame, then capture.";
  submitBtn.disabled = true;
  submitBtn.textContent = "Capture a photo first";
});

document.getElementById("register-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("form-error");
  errorEl.textContent = "";

  if (!capturedImageBase64) {
    errorEl.textContent = "Please capture a photo first.";
    return;
  }

  submitBtn.disabled = true;
  submitBtn.textContent = "Registering…";

  try {
    await Api.createStudent({
      name: document.getElementById("name").value.trim(),
      roll_number: document.getElementById("roll").value.trim(),
      class: document.getElementById("class").value.trim(),
      email: document.getElementById("stu-email").value.trim() || null,
      image_base64: capturedImageBase64,
    });
    window.location.href = "dashboard.html";
  } catch (err) {
    errorEl.textContent = err.message;
    submitBtn.disabled = false;
    submitBtn.textContent = "Register student";
  }
});

window.addEventListener("beforeunload", stopCamera);
window.addEventListener("pagehide", stopCamera);

startCamera();
