const API_BASE = (
  localStorage.getItem("API_BASE") || "http://localhost:8000"
).replace(/\/$/, "");

const els = {
  apiBaseLabel: document.getElementById("apiBaseLabel"),
  resultCount: document.getElementById("resultCount"),
  lastUpdated: document.getElementById("lastUpdated"),
  clusters: document.getElementById("clusters"),
  dailyReport: document.getElementById("dailyReport"),
  categorySelect: document.getElementById("categorySelect"),
  searchInput: document.getElementById("searchInput"),
  refreshBtn: document.getElementById("refreshBtn"),
  loadDailyReportBtn: document.getElementById("loadDailyReportBtn"),
};

els.apiBaseLabel.textContent = API_BASE;

function fmtDate(iso) {
  if (!iso) return "-";
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

async function apiGet(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${text}`);
  }
  return res.json();
}

function groupByCluster(articles) {
  const map = new Map();
  for (const a of articles) {
    const key = a.cluster_id ?? -1;
    if (!map.has(key)) map.set(key, []);
    map.get(key).push(a);
  }
  // Sort clusters by size desc, then by latest published
  const clusters = Array.from(map.entries()).map(([clusterId, items]) => {
    items.sort(
      (x, y) => new Date(y.published_at || 0) - new Date(x.published_at || 0),
    );
    return { clusterId, items };
  });
  clusters.sort((a, b) => b.items.length - a.items.length);
  return clusters;
}

function renderClusters(articles) {
  const clusters = groupByCluster(articles);
  els.clusters.innerHTML = "";

  if (!articles.length) {
    els.clusters.innerHTML = `<div class="muted">No articles found.</div>`;
    return;
  }

  for (const c of clusters) {
    const div = document.createElement("div");
    div.className = "cluster";

    const header = document.createElement("div");
    header.className = "cluster-header";

    const title = document.createElement("div");
    title.className = "title";
    title.textContent =
      c.clusterId === -1 ? "Unclustered" : `Cluster #${c.clusterId}`;

    const meta = document.createElement("div");
    meta.className = "meta";
    meta.textContent = `${c.items.length} article(s)`;

    header.appendChild(title);
    header.appendChild(meta);
    div.appendChild(header);

    for (const a of c.items) {
      const card = document.createElement("div");
      card.className = "article";

      card.innerHTML = `
        <h3><a href="${a.url}" target="_blank" rel="noreferrer">${escapeHtml(a.title)}</a></h3>
        <div class="meta">
          <span class="kv">${escapeHtml(a.source)}</span>
          <span class="kv">${escapeHtml(a.category || "Uncategorized")}</span>
          <span class="kv">${escapeHtml(fmtDate(a.published_at))}</span>
        </div>
        <div class="block">
          <div class="label">Summary</div>
          <div class="text">${escapeHtml(a.summary || "")}</div>
        </div>
        <div class="block">
          <div class="label">Key insight</div>
          <div class="text">${escapeHtml(a.insight || "")}</div>
        </div>
      `;

      div.appendChild(card);
    }

    els.clusters.appendChild(div);
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function loadLatest() {
  const category = els.categorySelect.value;
  const q = els.searchInput.value.trim();

  let path = "/news/latest?limit=80";
  if (q.length >= 2) {
    path = `/news/search?q=${encodeURIComponent(q)}&limit=80`;
  } else if (category) {
    path = `/news/category/${encodeURIComponent(category)}?limit=80`;
  }

  const data = await apiGet(path);
  els.resultCount.textContent = String(data.length);
  els.lastUpdated.textContent = new Date().toLocaleString();
  renderClusters(data);
}

async function loadDailyReport() {
  const data = await apiGet("/news/daily-report");
  const report = data?.payload?.report || "";
  const top = data?.payload?.top_stories || [];

  let html = "";
  if (top.length) {
    html += '<div class="block"><div class="label">Top stories</div>';
    html += "<ol>";
    for (const s of top) {
      html += `<li><a href="${s.url}" target="_blank" rel="noreferrer">${escapeHtml(s.title)}</a> <span class="muted">(${escapeHtml(s.source)})</span></li>`;
    }
    html += "</ol></div>";
  }

  html += `<div class="block"><div class="label">Report</div><div class="text">${escapeHtml(report)}</div></div>`;

  els.dailyReport.innerHTML =
    html || '<div class="muted">No report available.</div>';
}

els.refreshBtn.addEventListener("click", () => {
  loadLatest().catch((err) => {
    els.clusters.innerHTML = `<div class="muted">Error: ${escapeHtml(err.message)}</div>`;
  });
});

els.loadDailyReportBtn.addEventListener("click", () => {
  loadDailyReport().catch((err) => {
    els.dailyReport.innerHTML = `<div class="muted">Error: ${escapeHtml(err.message)}</div>`;
  });
});

els.categorySelect.addEventListener("change", () => {
  loadLatest().catch(() => {});
});

let searchDebounce;
els.searchInput.addEventListener("input", () => {
  clearTimeout(searchDebounce);
  searchDebounce = setTimeout(() => loadLatest().catch(() => {}), 350);
});

// Initial load
loadLatest().catch((err) => {
  els.clusters.innerHTML = `<div class="muted">Error: ${escapeHtml(err.message)}</div>`;
});
