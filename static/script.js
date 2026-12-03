// Frontend: only shows data. All the real work happens in the Python backend (app.py).
const $ = id => document.getElementById(id);
let editId = null;

const inr = n => "₹" + Number(n).toLocaleString("en-IN", {maximumFractionDigits: 2});
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

async function api(url, options) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

function json(method, body) {
  return {method, headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)};
}

async function refresh() {
  try {
    const q = encodeURIComponent($("search").value.trim());
    const [rows, s] = await Promise.all([
      api(`/api/bookings?q=${q}&sort=${$("sort").value}`),
      api("/api/summary")
    ]);
    renderList(rows);
    $("sTotal").textContent = s.total;
    $("sConf").textContent = s.confirmed;
    $("sCanc").textContent = s.cancelled;
    $("sRev").textContent = inr(s.revenue);
    $("sTop").textContent = s.top_destination ? `${s.top_destination} (${s.top_count})` : "-";
  } catch (err) {
    $("list").innerHTML = `<div class="empty">Cannot reach the server. Run app.py and reload.</div>`;
  }
}

function renderList(rows) {
  $("list").innerHTML = rows.length ? rows.map(b => `
    <article class="ticket ${b.status === "Cancelled" ? "cancelled" : ""}">
      <div>
        <div class="route">${esc(b.source)} to ${esc(b.destination)}</div>
        <div class="meta">#${b.id} · ${esc(b.name)} · ${esc(b.type)} · ${esc(b.date)}</div>
      </div>
      <div><div class="fare">${inr(b.fare)}</div><span class="tag">${b.status}</span></div>
      <div class="row-actions">
        <button class="ghost" data-act="edit" data-id="${b.id}">Update</button>
        ${b.status === "Confirmed" ? `<button class="ghost danger" data-act="cancel" data-id="${b.id}">Cancel booking</button>` : ""}
        <button class="ghost danger" data-act="delete" data-id="${b.id}">Delete</button>
      </div>
    </article>`).join("") : `<div class="empty">No bookings found. Add one using the form above.</div>`;
}

function resetForm() {
  editId = null;
  $("form").reset();
  $("msg").textContent = "";
  $("formTitle").textContent = "Add a booking";
  $("saveBtn").textContent = "Add booking";
  $("cancelEdit").hidden = true;
}

$("form").addEventListener("submit", async e => {
  e.preventDefault();
  const body = {
    name: $("name").value, type: $("type").value, source: $("source").value,
    destination: $("dest").value, date: $("date").value, fare: $("fare").value
  };
  try {
    if (editId) await api(`/api/bookings/${editId}`, json("PUT", body));
    else await api("/api/bookings", json("POST", body));
    resetForm();
    refresh();
  } catch (err) {
    $("msg").textContent = err.message;  // validation message from Python
  }
});

$("cancelEdit").addEventListener("click", resetForm);
$("search").addEventListener("input", refresh);
$("sort").addEventListener("change", refresh);

$("list").addEventListener("click", async e => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  try {
    if (btn.dataset.act === "cancel") {
      await api(`/api/bookings/${id}/cancel`, {method: "PATCH"});
    } else if (btn.dataset.act === "delete") {
      if (!confirm("Delete this booking permanently?")) return;
      await api(`/api/bookings/${id}`, {method: "DELETE"});
    } else if (btn.dataset.act === "edit") {
      const rows = await api("/api/bookings");
      const b = rows.find(x => x.id === id);
      editId = id;
      $("name").value = b.name; $("type").value = b.type; $("source").value = b.source;
      $("dest").value = b.destination; $("date").value = b.date; $("fare").value = b.fare;
      $("formTitle").textContent = "Update booking #" + id;
      $("saveBtn").textContent = "Save changes";
      $("cancelEdit").hidden = false;
      $("form").scrollIntoView({behavior: "smooth", block: "center"});
      return;
    }
    refresh();
  } catch (err) {
    alert(err.message);
  }
});

refresh();
