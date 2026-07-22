guardProtectedPage();

const filterDate = document.getElementById("filter-date");
const historyBody = document.getElementById("history-body");

async function loadHistory() {
  historyBody.innerHTML = `<tr><td colspan="6" style="color:var(--text-muted)">Loading…</td></tr>`;
  try {
    const records = await Api.getAttendance(filterDate.value || null);
    if (records.length === 0) {
      historyBody.innerHTML = `<tr><td colspan="6" style="color:var(--text-muted)">No records found.</td></tr>`;
      return;
    }
    historyBody.innerHTML = records
      .map(
        (r) => `
        <tr>
          <td class="mono">${r.roll_number || "-"}</td>
          <td>${r.student_name || "Unknown"}</td>
          <td class="mono">${r.date}</td>
          <td class="mono">${r.time}</td>
          <td>${r.method === "face" ? "Face scan" : "Manual"}</td>
          <td><span class="badge badge-${r.status}">${r.status}</span></td>
        </tr>`
      )
      .join("");
  } catch (err) {
    historyBody.innerHTML = `<tr><td colspan="6" style="color:var(--danger)">${err.message}</td></tr>`;
  }
}

filterDate.addEventListener("change", loadHistory);
document.getElementById("clear-filter").addEventListener("click", () => {
  filterDate.value = "";
  loadHistory();
});

loadHistory();
