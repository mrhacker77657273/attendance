guardProtectedPage();

document.getElementById("today-date").textContent = new Date().toLocaleDateString(undefined, {
  weekday: "long", year: "numeric", month: "long", day: "numeric",
});

async function loadDashboard() {
  try {
    const report = await Api.getDailyReport();
    document.getElementById("stat-total").textContent = report.total_students;
    document.getElementById("stat-present").textContent = report.present;
    document.getElementById("stat-late").textContent = report.late;
    document.getElementById("stat-absent").textContent = report.absent;

    const records = await Api.getAttendance(new Date().toISOString().slice(0, 10));
    const tbody = document.getElementById("recent-body");
    tbody.innerHTML = "";

    if (records.length === 0) {
      tbody.innerHTML = `<tr><td colspan="5" style="color:var(--text-muted)">No check-ins yet today.</td></tr>`;
      return;
    }

    records.slice(0, 8).forEach((r) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td class="mono">${r.roll_number || "-"}</td>
        <td>${r.student_name || "Unknown"}</td>
        <td class="mono">${r.time}</td>
        <td>${r.method === "face" ? "Face scan" : "Manual"}</td>
        <td><span class="badge badge-${r.status}">${r.status}</span></td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    document.getElementById("recent-body").innerHTML =
      `<tr><td colspan="5" style="color:var(--danger)">${err.message}</td></tr>`;
  }
}

loadDashboard();
