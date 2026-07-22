guardProtectedPage();

const reportDate = document.getElementById("report-date");
const reportClass = document.getElementById("report-class");
const reportBody = document.getElementById("report-body");

reportDate.value = new Date().toISOString().slice(0, 10);

async function loadReport() {
  reportBody.innerHTML = `<tr><td colspan="4" style="color:var(--text-muted)">Loading…</td></tr>`;
  try {
    const report = await Api.getDailyReport(reportDate.value, reportClass.value.trim() || null);

    document.getElementById("r-total").textContent = report.total_students;
    document.getElementById("r-present").textContent = report.present;
    document.getElementById("r-late").textContent = report.late;
    document.getElementById("r-absent").textContent = report.absent;

    if (report.rows.length === 0) {
      reportBody.innerHTML = `<tr><td colspan="4" style="color:var(--text-muted)">No students found.</td></tr>`;
      return;
    }

    reportBody.innerHTML = report.rows
      .map(
        (row) => `
        <tr>
          <td class="mono">${row.roll_number}</td>
          <td>${row.name}</td>
          <td><span class="badge badge-${row.status}">${row.status}</span></td>
          <td class="mono">${row.time || "-"}</td>
        </tr>`
      )
      .join("");
  } catch (err) {
    reportBody.innerHTML = `<tr><td colspan="4" style="color:var(--danger)">${err.message}</td></tr>`;
  }
}

document.getElementById("load-report-btn").addEventListener("click", loadReport);

document.getElementById("export-btn").addEventListener("click", (e) => {
  e.preventDefault();
  const url = Api.exportCsvUrl(reportDate.value, reportClass.value.trim() || null);
  // CSV export requires the auth token; fetch it as a blob then trigger download.
  fetch(url, { headers: { Authorization: `Bearer ${Api.token()}` } })
    .then((res) => res.blob())
    .then((blob) => {
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = `attendance_${reportDate.value}.csv`;
      link.click();
    });
});

loadReport();
