// Central API client for the Face Attendance System frontend.
// Change API_BASE_URL to point at your running FastAPI backend.
const API_BASE_URL = "http://localhost:8000";

const Api = {
  token() {
    return localStorage.getItem("fas_token");
  },

  setToken(token) {
    localStorage.setItem("fas_token", token);
  },

  clearToken() {
    localStorage.removeItem("fas_token");
  },

  isLoggedIn() {
    return !!this.token();
  },

  async request(path, { method = "GET", body = null, auth = true } = {}) {
    const headers = { "Content-Type": "application/json" };
    if (auth && this.token()) {
      headers["Authorization"] = `Bearer ${this.token()}`;
    }

    const res = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : null,
    });

    if (res.status === 401) {
      this.clearToken();
      window.location.href = "login.html";
      return null;
    }

    if (!res.ok) {
      let detail = "Something went wrong";
      try {
        const errJson = await res.json();
        detail = errJson.detail || detail;
      } catch (_) {}
      throw new Error(detail);
    }

    if (res.headers.get("content-type")?.includes("application/json")) {
      return res.json();
    }
    return res;
  },

  // ---- Auth ----
  login(email, password) {
    return this.request("/auth/login", { method: "POST", body: { email, password }, auth: false });
  },
  register(name, email, password) {
    return this.request("/auth/register", { method: "POST", body: { name, email, password }, auth: false });
  },

  // ---- Students ----
  getStudents(studentClass = null) {
    const q = studentClass ? `?student_class=${encodeURIComponent(studentClass)}` : "";
    return this.request(`/students${q}`);
  },
  getStudent(id) {
    return this.request(`/students/${id}`);
  },
  createStudent(payload) {
    return this.request("/students", { method: "POST", body: payload });
  },
  deleteStudent(id) {
    return this.request(`/students/${id}`, { method: "DELETE" });
  },

  // ---- Attendance ----
  markAttendance(studentId, status = "present", method = "manual") {
    return this.request("/attendance/mark", {
      method: "POST",
      body: { student_id: studentId, status, method },
    });
  },
  getAttendance(date = null, studentId = null) {
    const params = new URLSearchParams();
    if (date) params.append("date", date);
    if (studentId) params.append("student_id", studentId);
    const q = params.toString() ? `?${params}` : "";
    return this.request(`/attendance${q}`);
  },

  // ---- Recognition ----
  recognizeFace(imageBase64, sessionClass = null) {
    return this.request("/recognition/recognize", {
      method: "POST",
      body: { image_base64: imageBase64, session_class: sessionClass },
    });
  },

  // ---- Reports ----
  getDailyReport(date = null, studentClass = null) {
    const params = new URLSearchParams();
    if (date) params.append("date", date);
    if (studentClass) params.append("student_class", studentClass);
    const q = params.toString() ? `?${params}` : "";
    return this.request(`/reports/daily${q}`);
  },
  getMonthlyReport(year, month, studentClass = null) {
    const params = new URLSearchParams({ year, month });
    if (studentClass) params.append("student_class", studentClass);
    return this.request(`/reports/monthly?${params}`);
  },
  exportCsvUrl(date = null, studentClass = null) {
    const params = new URLSearchParams();
    if (date) params.append("date", date);
    if (studentClass) params.append("student_class", studentClass);
    const q = params.toString() ? `?${params}` : "";
    return `${API_BASE_URL}/reports/export/csv${q}`;
  },
};
