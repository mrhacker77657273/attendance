guardProtectedPage();

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const scanner = document.getElementById("scanner");
const scanStatus = document.getElementById("scan-status");
const scanBtn = document.getElementById("scan-btn");
const autoBtn = document.getElementById("auto-btn");
const classFilter = document.getElementById("class-filter");
const sessionBody = document.getElementById("session-body");

let stream = null;
let autoInterval = null;
let busy = false;
const sessionLog = [];

async function startCamera() {
  // Mobile browsers only expose the camera on HTTPS (or localhost). Over
  // plain http:// on a phone, mediaDevices is simply missing — catch that
  // case first so the message points at the real problem.
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    scanStatus.textContent =
      "Camera isn't available here. On a phone, the site must be served over HTTPS (or opened as localhost) for camera access to work.";
    scanStatus.classList.add("error");
    return;
  }

  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
    video.srcObject = stream;
    scanStatus.textContent = "Ready. Press \u201cScan face\u201d when a student is in frame.";
  } catch (err) {
    if (err.name === "NotAllowedError") {
      scanStatus.textContent = "Camera access denied. Allow camera permission for this site in your browser settings and reload.";
    } else if (err.name === "NotFoundError") {
      scanStatus.textContent = "No camera found on this device.";
    } else {
      scanStatus.textContent = "Couldn't start the camera: " + err.message;
    }
    scanStatus.classList.add("error");
  }
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }
  if (autoInterval) {
    clearInterval(autoInterval);
    autoInterval = null;
  }
}

function captureFrame() {
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext("2d").drawImage(video, 0, 0);
  return canvas.toDataURL("image/jpeg", 0.85);
}

async function scanOnce() {
  if (busy) return;
  busy = true;
  scanBtn.disabled = true;
  scanStatus.classList.remove("success", "error");
  scanStatus.textContent = "Scanning…";

  try {
    const image = captureFrame();
    const result = await Api.recognizeFace(image, classFilter.value.trim() || null);

    if (result.matched) {
      scanner.classList.add("matched");
      scanStatus.classList.add("success");
      scanStatus.textContent = `${result.message} (${Math.round((result.confidence || 0) * 100)}% match)`;

      if (result.attendance_marked) {
        sessionLog.unshift({
          name: result.student.name,
          roll: result.student.roll_number,
          time: new Date().toLocaleTimeString(),
          confidence: result.confidence,
        });
        renderSessionLog();
      }
      setTimeout(() => scanner.classList.remove("matched"), 1500);
    } else {
      scanStatus.classList.add("error");
      scanStatus.textContent = result.message;
    }
  } catch (err) {
    scanStatus.classList.add("error");
    scanStatus.textContent = err.message;
  } finally {
    busy = false;
    scanBtn.disabled = false;
  }
}

function renderSessionLog() {
  if (sessionLog.length === 0) {
    sessionBody.innerHTML = `<tr><td colspan="4" style="color:var(--text-muted)">No scans yet.</td></tr>`;
    return;
  }
  sessionBody.innerHTML = sessionLog
    .map(
      (r) => `
      <tr>
        <td>${r.name}</td>
        <td class="mono">${r.roll}</td>
        <td class="mono">${r.time}</td>
        <td>${Math.round((r.confidence || 0) * 100)}%</td>
      </tr>`
    )
    .join("");
}

scanBtn.addEventListener("click", scanOnce);

autoBtn.addEventListener("click", () => {
  if (autoInterval) {
    clearInterval(autoInterval);
    autoInterval = null;
    autoBtn.textContent = "Enable auto-scan";
    scanBtn.disabled = false;
  } else {
    autoInterval = setInterval(scanOnce, 3500);
    autoBtn.textContent = "Disable auto-scan";
    scanBtn.disabled = true;
  }
});

// 'beforeunload' is unreliable on mobile Safari/Chrome when a tab is
// backgrounded or swiped away, so also release the camera on pagehide.
window.addEventListener("beforeunload", stopCamera);
window.addEventListener("pagehide", stopCamera);

startCamera();
