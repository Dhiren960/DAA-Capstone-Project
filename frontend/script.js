const SAMPLE_PARCELS = `id,weight,priority,deadline,destination
P1,4,40,3,B
P2,6,30,1,C
P3,3,50,2,D
P4,5,35,5,E
P5,2,20,4,F
P6,7,60,2,B
P7,4,25,6,G
P8,3,45,3,H`;
const SAMPLE_ROADS = `from,to,distance
Depot,A,4
Depot,B,7
A,B,2
A,C,5
B,D,3
C,D,4
C,E,6
D,F,5
E,F,2
E,G,3
F,H,4
G,H,6`;

const $ = id => document.getElementById(id);

// ---------- reading the input ----------
function lines(text) { return text.trim().split("\n").slice(1).filter(l => l.trim()); }
function parseParcels(text) {
  return lines(text).map(l => {
    const [id, w, p, d, dest] = l.split(",").map(s => s.trim());
    return { id, weight: +w, priority: +p, deadline: +d, destination: dest };
  });
}
function parseRoads(text) {                       // adjacency list
  const adj = {};
  lines(text).forEach(l => {
    const [u, v, w] = l.split(",").map(s => s.trim());
    (adj[u] ??= {})[v] = +w;
    (adj[v] ??= {})[u] = +w;                      // roads are two-way
  });
  return adj;
}

// ---------- sorting: earliest deadline first, then higher priority ----------
const cmp = (a, b) => (a.deadline - b.deadline) || (b.priority - a.priority);

function mergeSort(a) {
  if (a.length <= 1) return a.slice();
  const m = a.length >> 1, l = mergeSort(a.slice(0, m)), r = mergeSort(a.slice(m));
  const out = []; let i = 0, j = 0;
  while (i < l.length && j < r.length) out.push(cmp(l[i], r[j]) <= 0 ? l[i++] : r[j++]);
  return out.concat(l.slice(i), r.slice(j));
}
function insertionSort(a) {
  a = a.slice();
  for (let i = 1; i < a.length; i++) {
    const c = a[i]; let j = i - 1;
    while (j >= 0 && cmp(a[j], c) > 0) { a[j + 1] = a[j]; j--; }
    a[j + 1] = c;
  }
  return a;
}
function quickSort(a) {
  if (a.length <= 1) return a.slice();
  const p = a[Math.floor(Math.random() * a.length)];
  return [...quickSort(a.filter(x => cmp(x, p) < 0)), ...a.filter(x => cmp(x, p) === 0), ...quickSort(a.filter(x => cmp(x, p) > 0))];
}

// ---------- 0/1 knapsack (dynamic programming) ----------
function knapsack(parcels, cap) {
  const n = parcels.length;
  const dp = Array.from({ length: n + 1 }, () => Array(cap + 1).fill(0));
  for (let i = 1; i <= n; i++) {
    const { weight, priority } = parcels[i - 1];
    for (let w = 0; w <= cap; w++) {
      dp[i][w] = dp[i - 1][w];                                            // skip parcel i
      if (weight <= w) dp[i][w] = Math.max(dp[i][w], dp[i - 1][w - weight] + priority);   // take it
    }
  }
  const chosen = []; let w = cap;
  for (let i = n; i > 0; i--) {                                           // trace back
    if (dp[i][w] !== dp[i - 1][w]) { chosen.unshift(parcels[i - 1]); w -= parcels[i - 1].weight; }
  }
  return { best: dp[n][cap], chosen, dp };
}

// ---------- Dijkstra with a min-heap ----------
class MinHeap {
  constructor() { this.h = []; }
  get size() { return this.h.length; }
  push(x) {
    const h = this.h; h.push(x); let i = h.length - 1;
    while (i > 0) { const p = (i - 1) >> 1; if (h[p][0] <= h[i][0]) break; [h[p], h[i]] = [h[i], h[p]]; i = p; }
  }
  pop() {
    const h = this.h, top = h[0], last = h.pop();
    if (h.length) {
      h[0] = last; let i = 0;
      for (;;) {
        const l = 2 * i + 1, r = l + 1; let s = i;
        if (l < h.length && h[l][0] < h[s][0]) s = l;
        if (r < h.length && h[r][0] < h[s][0]) s = r;
        if (s === i) break;
        [h[s], h[i]] = [h[i], h[s]]; i = s;
      }
    }
    return top;
  }
}
function dijkstra(adj, src) {
  const dist = {}, prev = {};
  for (const k in adj) { dist[k] = Infinity; prev[k] = null; }
  dist[src] = 0;
  const q = new MinHeap(); q.push([0, src]);
  while (q.size) {
    const [d, u] = q.pop();
    if (d > dist[u]) continue;                    // old entry, skip
    for (const v in adj[u]) {
      const nd = d + adj[u][v];
      if (nd < dist[v]) { dist[v] = nd; prev[v] = u; q.push([nd, v]); }
    }
  }
  return { dist, prev };
}
function buildPath(prev, t) { const p = []; for (; t !== null; t = prev[t]) p.push(t); return p.reverse(); }

// ---------- nearest-neighbour route ----------
function nearestNeighbour(adj, depot, stops) {
  const left = new Set(stops); left.delete(depot);
  const order = [depot]; let cur = depot, total = 0;
  while (left.size) {
    const { dist } = dijkstra(adj, cur);
    const next = [...left].sort().reduce((a, b) => dist[b] < dist[a] ? b : a);
    total += dist[next]; order.push(next); left.delete(next); cur = next;
  }
  total += dijkstra(adj, cur).dist[depot]; order.push(depot);
  return { order, total };
}

// ---------- showing the result ----------
function table(head, rows, classes = []) {
  return "<table><tr>" + head.map(h => `<th>${h}</th>`).join("") + "</tr>" +
    rows.map((r, i) => `<tr class="${classes[i] || ""}">` + r.map(c => `<td>${c}</td>`).join("") + "</tr>").join("") + "</table>";
}

function planTrip() {
  $("error").textContent = "";
  try {
    const parcels = parseParcels($("parcels").value), adj = parseRoads($("roads").value);
    const cap = parseInt($("capacity").value), depot = $("depot").value.trim();
    if (isNaN(cap) || cap < 0) throw new Error("Capacity must be a whole number, 0 or more");
    if (!adj[depot]) throw new Error(`Depot '${depot}' is not in the roads list`);
    parcels.forEach(p => { if (!adj[p.destination]) throw new Error(`Destination '${p.destination}' of ${p.id} is not in the roads list`); });

    const sorted = mergeSort(parcels);
    const { best, chosen, dp } = knapsack(sorted, cap);
    const ids = new Set(chosen.map(p => p.id));
    $("result").hidden = false;
    $("sorted").innerHTML = table(["ID", "Weight", "Priority", "Deadline", "Destination", "Loaded"],
      sorted.map(p => [p.id, p.weight, p.priority, p.deadline, p.destination, ids.has(p.id) ? "Yes" : "No"]),
      sorted.map(p => ids.has(p.id) ? "loaded" : ""));

    const cols = Math.min(cap, 30) + 1;
    $("dp").innerHTML = table(["Parcel", ...Array.from({ length: cols }, (_, i) => i)],
      dp.map((row, i) => [i === 0 ? "none" : sorted[i - 1].id, ...row.slice(0, cols)]));

    if (!chosen.length) { $("summary").textContent = "No parcel fits in this vehicle, so there is no trip to plan."; $("graph").innerHTML = ""; return; }

    const stops = [...new Set(chosen.map(p => p.destination))].sort();
    const { dist, prev } = dijkstra(adj, depot);
    stops.forEach(s => { if (dist[s] === Infinity) throw new Error(`Stop '${s}' cannot be reached from the depot`); });
    const { order, total } = nearestNeighbour(adj, depot, stops);
    drawGraph(adj, depot, stops, order);
    $("summary").innerHTML =
      `<b>Parcels loaded:</b> ${chosen.map(p => p.id).join(", ")}<br>` +
      `<b>Total weight:</b> ${chosen.reduce((s, p) => s + p.weight, 0)} / ${cap} kg<br>` +
      `<b>Total priority:</b> ${best}<br><br><b>Shortest paths from ${depot}:</b><br>` +
      stops.map(s => `${s}: ${dist[s]} km (${buildPath(prev, s).join(" → ")})`).join("<br>") +
      `<br><br><b>Delivery route:</b> ${order.join(" → ")}<br><b>Total distance:</b> ${total} km`;
  } catch (e) {
    $("error").textContent = e.message;
  }
}

// ---------- route graph (SVG) ----------
function drawGraph(adj, depot, stops, order) {
  const used = new Set();                         // roads used by the route
  for (let i = 0; i < order.length - 1; i++) {
    const p = buildPath(dijkstra(adj, order[i]).prev, order[i + 1]);
    for (let j = 0; j < p.length - 1; j++) used.add([p[j], p[j + 1]].sort().join("|"));
  }
  const names = Object.keys(adj), pos = {};
  names.forEach((n, i) => {                       // place the locations on a circle
    const a = 2 * Math.PI * i / names.length - Math.PI / 2;
    pos[n] = [250 + 160 * Math.cos(a), 200 + 150 * Math.sin(a)];
  });
  let edges = "", labels = "", nodes = "";
  const done = new Set();
  for (const u in adj) for (const v in adj[u]) {
    const k = [u, v].sort().join("|");
    if (done.has(k)) continue;
    done.add(k);
    const [x1, y1] = pos[u], [x2, y2] = pos[v];
    edges += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="road${used.has(k) ? " on" : ""}"/>`;
    labels += `<text x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2}" class="dist">${adj[u][v]}</text>`;
  }
  for (const n of names) {
    const cls = n === depot ? "depot" : stops.includes(n) ? "stop" : "node";
    nodes += `<circle cx="${pos[n][0]}" cy="${pos[n][1]}" r="17" class="${cls}"/>` +
             `<text x="${pos[n][0]}" y="${pos[n][1] + 4}" class="name ${cls}">${n}</text>`;
  }
  $("graph").innerHTML = `<svg viewBox="0 0 500 400" class="graph">${edges}${labels}${nodes}</svg>`;
}

// ---------- performance test ----------
function randomData(n) {
  const nodes = Math.max(10, Math.floor(n / 5)), names = ["Depot"];
  for (let i = 1; i < nodes; i++) names.push("N" + i);
  const r = k => Math.floor(Math.random() * k), adj = {};
  const road = (u, v, w) => { (adj[u] ??= {})[v] = w; (adj[v] ??= {})[u] = w; };
  for (let i = 1; i < nodes; i++) road(names[i], names[r(i)], 1 + r(20));
  for (let i = 0; i < nodes * 2; i++) { const u = r(nodes), v = r(nodes); if (u !== v) road(names[u], names[v], 1 + r(20)); }
  const parcels = Array.from({ length: n }, (_, i) => ({
    id: "P" + (i + 1), weight: 1 + r(10), priority: 10 + r(91), deadline: 1 + r(30), destination: names[1 + r(nodes - 1)] }));
  return { adj, parcels };
}
const time = fn => { const t = performance.now(); const result = fn(); return [result, performance.now() - t]; };

function runPerformance() {
  const rows = [];
  for (const n of [10, 50, 100, 200, 500, 1000]) {
    const { adj, parcels } = randomData(n);
    const cap = Math.min(200, Math.floor(parcels.reduce((s, p) => s + p.weight, 0) / 3));
    const [merged, tm] = time(() => mergeSort(parcels));
    const [, ti] = time(() => insertionSort(parcels));
    const [, tq] = time(() => quickSort(parcels));
    const [k, tk] = time(() => knapsack(merged, cap));
    const stops = [...new Set(k.chosen.map(p => p.destination))].sort();
    const [, tr] = time(() => nearestNeighbour(adj, "Depot", stops));
    rows.push([n, tm, ti, tq, tk, tr].map((v, i) => i ? v.toFixed(3) : v));
  }
  $("perf").innerHTML = "<p>Runtime in milliseconds</p>" + table(["Parcels", "Merge", "Insertion", "Quick", "Knapsack", "Route"], rows);
}

// ---------- start ----------
$("parcels").value = SAMPLE_PARCELS;
$("roads").value = SAMPLE_ROADS;
$("planBtn").addEventListener("click", planTrip);
$("perfBtn").addEventListener("click", runPerformance);
document.querySelectorAll("input[type=file]").forEach(f => f.addEventListener("change", e => {
  const file = e.target.files[0];
  if (file) file.text().then(t => { $(f.dataset.target).value = t; });
}));