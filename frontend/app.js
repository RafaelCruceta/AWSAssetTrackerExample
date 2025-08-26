
// Replace this after deploying the backend (SAM output 'ApiUrl').
// Example: const API_BASE_URL = "https://abc123.execute-api.us-east-1.amazonaws.com";
const API_BASE_URL = "<https://5kvi1ncle1.execute-api.us-east-1.amazonaws.com>";

async function api(path, opts={}) {
  const res = await fetch(API_BASE_URL + path, {
    headers: { "Content-Type": "application/json" },
    ...opts
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json();
}

async function listAssets() {
  const data = await api("/assets");
  const list = document.getElementById("list");
  list.innerHTML = "";
  for (const item of (data.items || [])) {
    const li = document.createElement("li");
    li.className = "asset";
    const header = document.createElement("div");
    header.className = "asset-header";
    header.innerHTML = `<strong>${item.name}</strong> <small>${item.assetId}</small>`;
    const meta = document.createElement("pre");
    meta.textContent = JSON.stringify(item, null, 2);
    const del = document.createElement("button");
    del.textContent = "Delete";
    del.onclick = async () => {
      if (!confirm("Delete this asset?")) return;
      await api("/assets/" + item.assetId, { method: "DELETE" });
      await listAssets();
    };
    li.appendChild(header);
    li.appendChild(meta);
    li.appendChild(del);
    list.appendChild(li);
  }
}

document.getElementById("refresh").onclick = listAssets;

document.getElementById("asset-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = document.getElementById("form-msg");
  msg.textContent = "";
  try {
    const payload = {
      assetId: document.getElementById("assetId").value || undefined,
      name: document.getElementById("name").value,
      status: document.getElementById("status").value || "unknown",
      location: document.getElementById("location").value || "unspecified",
    };
    const metaRaw = document.getElementById("metadata").value.trim();
    if (metaRaw) payload.metadata = JSON.parse(metaRaw);
    const saved = await api("/assets", { method: "POST", body: JSON.stringify(payload) });
    msg.textContent = "Saved asset " + saved.assetId;
    (document.getElementById("asset-form")).reset();
    await listAssets();
  } catch (err) {
    msg.textContent = "Error: " + err.message;
  }
});

// Initial load
listAssets().catch(console.error);
