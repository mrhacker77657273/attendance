guardProtectedPage();

const rosterBody = document.getElementById("roster-body");
const rosterClass = document.getElementById("roster-class");

async function loadRoster() {
  rosterBody.innerHTML = `<tr><td colspan="5" style="color:var(--text-muted)">Loading…</td></tr>`;
  try {
    const students = await Api.getStudents(rosterClass.value.trim() || null);
    if (students.length === 0) {
      rosterBody.innerHTML = `<tr><td colspan="5" style="color:var(--text-muted)">No students registered yet.</td></tr>`;
      return;
    }
    rosterBody.innerHTML = students
      .map(
        (s) => `
        <tr>
          <td class="mono">${s.roll_number}</td>
          <td>${s.name}</td>
          <td>${s.student_class}</td>
          <td>${s.email || "-"}</td>
          <td><button class="btn btn-danger" data-id="${s.id}" data-name="${s.name}">Remove</button></td>
        </tr>`
      )
      .join("");

    rosterBody.querySelectorAll("button[data-id]").forEach((btn) => {
      btn.addEventListener("click", () => removeStudent(btn.dataset.id, btn.dataset.name));
    });
  } catch (err) {
    rosterBody.innerHTML = `<tr><td colspan="5" style="color:var(--danger)">${err.message}</td></tr>`;
  }
}

async function removeStudent(id, name) {
  if (!confirm(`Remove ${name} from the roster? This cannot be undone.`)) return;
  try {
    await Api.deleteStudent(id);
    loadRoster();
  } catch (err) {
    alert(err.message);
  }
}

rosterClass.addEventListener("input", () => {
  clearTimeout(window._rosterDebounce);
  window._rosterDebounce = setTimeout(loadRoster, 300);
});

loadRoster();
