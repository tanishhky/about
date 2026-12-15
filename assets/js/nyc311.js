// NYC 311 data story: draws every chart from /assets/data/nyc311.json and redraws on filter changes.
// Colors are CSS classes on room tokens (site.css, "nyc 311"); nothing here picks a color.
(function () {
  var root = document.getElementById("nyc311");
  if (!root) return;
  var NS = "http://www.w3.org/2000/svg";
  var MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  var D, S = { fam: -1, bor: -1, burst: false };

  function el(tag, attrs, text) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }
  function fmt(n) { return Math.round(n).toLocaleString("en-US"); }
  function hrs(h) { return h < 1 ? Math.round(h * 60) + " min" : h < 48 ? h.toFixed(1) + " h" : (h / 24).toFixed(1) + " days"; }
  function svg(box, w, h, label) {
    var old = box.querySelector("svg");
    if (old) old.remove();
    var s = el("svg", { viewBox: "0 0 " + w + " " + h, class: "cc", role: "img", "aria-label": label });
    box.insertBefore(s, box.firstChild);
    return s;
  }
  function tip(box, html, x, y) {
    var t = box.querySelector(".cc-tip");
    if (html == null) { t.hidden = true; return; }
    t.innerHTML = html; t.hidden = false;
    var left = x + 14;
    if (left + t.offsetWidth > box.clientWidth + box.scrollLeft) left = x - t.offsetWidth - 14;
    t.style.left = left + "px"; t.style.top = Math.max(0, y - 46) + "px";
  }
  function local(box, ev) {
    var b = box.getBoundingClientRect();
    return [ev.clientX - b.left + box.scrollLeft, ev.clientY - b.top];
  }
  function hover(box, s, find) {
    // one listener per chart: find(x, y) in viewBox units returns [html, cssX, cssY] or null
    s.addEventListener("pointermove", function (ev) {
      var r = s.getBoundingClientRect(), k = s.viewBox.baseVal.width / r.width;
      var hit = find((ev.clientX - r.left) * k, (ev.clientY - r.top) * k);
      if (!hit) { tip(box, null); return; }
      var p = local(box, ev);
      tip(box, hit, p[0], p[1]);
    });
    s.addEventListener("pointerleave", function () { tip(box, null); });
  }
  function fams() { return S.fam < 0 ? D.families.map(function (_, i) { return i; }) : [S.fam]; }
  function bors() { return S.bor < 0 ? D.boroughs.map(function (_, j) { return j; }) : [S.bor]; }
  function cube(key, fs, bs, len) {
    var out = new Array(len).fill(0), layers = S.burst ? [0, 1] : [0];
    layers.forEach(function (b) { fs.forEach(function (f) { bs.forEach(function (j) {
      var row = D[key][b][f][j];
      for (var i = 0; i < len; i++) out[i] += row[i];
    }); }); });
    return out;
  }
  function sum(a) { return a.reduce(function (x, y) { return x + y; }, 0); }
  function nice(max) {
    var p = Math.pow(10, Math.floor(Math.log10(max))), m = max / p;
    var step = (m <= 2 ? 0.5 : m <= 5 ? 1 : 2) * p;
    return { step: step, top: Math.ceil(max / step) * step };
  }
  function label(id, text) { var n = root.querySelector('[data-for="' + id + '"]'); if (n) n.textContent = text; }
  function scope() {
    var f = S.fam < 0 ? "all families" : D.families[S.fam];
    var b = S.bor < 0 ? "all boroughs" : D.boroughs[S.bor];
    return f + " · " + b;
  }

  // 01 what: bars by family for the borough filter; click a bar to filter
  function drawWhat() {
    var box = root.querySelector("#c-what"), all = D.families.map(function (_, i) { return sum(cube("mb", [i], bors(), 12)); });
    var order = all.map(function (v, i) { return i; }).sort(function (a, b) { return all[b] - all[a]; });
    var W = 1000, L = 210, R = 110, row = 34, H = row * order.length + 10, max = Math.max.apply(null, all);
    var s = svg(box, W, H, "Requests by family");
    order.forEach(function (f, k) {
      var y = 6 + k * row, w = (W - L - R) * all[f] / max;
      var g = el("g", { class: "bar" + (S.fam === f ? " on" : S.fam >= 0 ? " off" : ""), "data-f": f, style: "cursor:pointer" });
      g.appendChild(el("rect", { x: 0, y: y - 4, width: W, height: row, class: "hitrow" }));
      g.appendChild(el("text", { x: L - 14, y: y + 18, "text-anchor": "end", class: "name" }, D.families[f]));
      g.appendChild(el("rect", { x: L, y: y + 4, width: Math.max(w, 2), height: row - 12, rx: 3, class: "bfill" }));
      g.appendChild(el("text", { x: L + w + 8, y: y + 18, class: "val" }, fmt(all[f])));
      g.addEventListener("click", function () { setFam(S.fam === f ? -1 : f); });
      s.appendChild(g);
    });
    label("c-what", S.bor < 0 ? "All boroughs" : D.boroughs[S.bor]);
  }

  // 02 when in the year: one small chart per family (each on its own scale) until a family is picked
  function drawMonthGrid() {
    var box = root.querySelector("#c-month"), cols = 3, cwid = 320, chgt = 150, gap = 20;
    var W = cols * cwid + (cols - 1) * gap, H = 3 * chgt + 2 * gap;
    var s = svg(box, W, H, "Requests by month for each family, " + (S.bor < 0 ? "all boroughs" : D.boroughs[S.bor]));
    var hits = [];
    D.families.forEach(function (name, f) {
      var v = cube("mb", [f], bors(), 12), mx = Math.max.apply(null, v) || 1, mn = Math.min.apply(null, v);
      var ox = (f % cols) * (cwid + gap), oy = Math.floor(f / cols) * (chgt + gap), top = 34, ph = chgt - top - 22, bw = cwid / 12;
      var g = el("g", { class: "sm", style: "cursor:pointer" });
      g.appendChild(el("rect", { x: ox, y: oy, width: cwid, height: chgt, class: "hitrow" }));
      g.appendChild(el("text", { x: ox, y: oy + 14, class: "name" }, name));
      g.appendChild(el("text", { x: ox + cwid, y: oy + 14, "text-anchor": "end", class: "val" }, mn ? (mx / mn).toFixed(1) + "x" : ""));
      g.appendChild(el("line", { x1: ox, x2: ox + cwid, y1: oy + top + ph, y2: oy + top + ph, class: "grid" }));
      v.forEach(function (x, m) {
        var h = ph * x / mx;
        g.appendChild(el("rect", { x: ox + m * bw + bw * 0.15, y: oy + top + ph - h, width: bw * 0.7, height: Math.max(h, 1), rx: 2, class: "col" }));
        hits.push([ox + m * bw, oy, bw, chgt, name, m, x]);
      });
      ["J", "A", "J", "O"].forEach(function (t, k) { g.appendChild(el("text", { x: ox + (k * 3 + 0.5) * bw, y: oy + chgt - 4, "text-anchor": "middle" }, MON[k * 3].toUpperCase())); });
      g.addEventListener("click", function () { setFam(f); });
      s.appendChild(g);
    });
    hover(box, s, function (x, y) {
      for (var i = 0; i < hits.length; i++) {
        var h = hits[i];
        if (x >= h[0] && x < h[0] + h[2] && y >= h[1] && y < h[1] + h[3]) return "<span>" + h[4] + " \u00b7 " + MON[h[5]] + "</span><br><b>" + fmt(h[6]) + "</b>";
      }
      return null;
    });
    label("c-month", "Each family on its own scale \u00b7 busiest month over quietest");
  }

  // 02 when in the year, one family: monthly columns
  function drawMonth() {
    if (S.fam < 0) return drawMonthGrid();
    var box = root.querySelector("#c-month"), v = cube("mb", fams(), bors(), 12);
    var W = 1000, L = 70, R = 20, T = 16, B = 34, H = 300, ph = H - T - B, cw = (W - L - R) / 12, n = nice(Math.max.apply(null, v) || 1);
    var s = svg(box, W, H, "Requests by month, " + scope());
    for (var t = 0; t <= n.top; t += n.step) {
      var y = T + ph - ph * t / n.top;
      s.appendChild(el("line", { x1: L, x2: W - R, y1: y, y2: y, class: "grid" }));
      s.appendChild(el("text", { x: L - 10, y: y + 4, "text-anchor": "end" }, fmt(t)));
    }
    v.forEach(function (x, m) {
      var h = ph * x / n.top;
      s.appendChild(el("rect", { x: L + m * cw + cw * 0.18, y: T + ph - h, width: cw * 0.64, height: Math.max(h, 1), rx: 3, class: "col" }));
      s.appendChild(el("text", { x: L + m * cw + cw / 2, y: H - 10, "text-anchor": "middle" }, MON[m].toUpperCase()));
    });
    hover(box, s, function (x) {
      var m = Math.floor((x - L) / cw);
      return m >= 0 && m < 12 ? "<span>" + MON[m] + " 2024</span><br><b>" + fmt(v[m]) + "</b>" : null;
    });
    label("c-month", scope());
  }

  // 03 when in the week: weekday by hour heatmap
  function drawWeek() {
    var box = root.querySelector("#c-week"), v = cube("wh", fams(), bors(), 168), max = Math.max.apply(null, v) || 1;
    var W = 1000, L = 56, T = 10, cw = (W - L - 10) / 24, ch = 34, H = T + 7 * ch + 30;
    var s = svg(box, W, H, "Requests by weekday and hour, " + scope());
    for (var d = 0; d < 7; d++) {
      s.appendChild(el("text", { x: L - 10, y: T + d * ch + ch / 2 + 4, "text-anchor": "end" }, DAY[d].toUpperCase()));
      for (var h = 0; h < 24; h++) {
        var x = v[d * 24 + h] / max;
        s.appendChild(el("rect", { x: L + h * cw + 1, y: T + d * ch + 1, width: cw - 2, height: ch - 2, rx: 2, class: "heat", "fill-opacity": (0.05 + 0.95 * x).toFixed(3) }));
      }
    }
    for (var hh = 0; hh < 24; hh += 3) s.appendChild(el("text", { x: L + hh * cw + 2, y: H - 8 }, (hh < 10 ? "0" : "") + hh + ":00"));
    hover(box, s, function (x, y) {
      var h = Math.floor((x - L) / cw), d = Math.floor((y - T) / ch);
      if (h < 0 || h > 23 || d < 0 || d > 6) return null;
      return "<span>" + DAY[d] + " " + (h < 10 ? "0" : "") + h + ":00</span><br><b>" + fmt(v[d * 24 + h]) + "</b>";
    });
    label("c-week", scope());
  }

  // 04 where: grid map, log-scaled shading; the burst point drawn on its own when switched on
  function drawMap() {
    var box = root.querySelector("#c-map"), G = D.grid, cells = {}, max = 1;
    fams().forEach(function (f) { D.geo[f].forEach(function (c) { var k = c[0] + "," + c[1]; cells[k] = (cells[k] || 0) + c[2]; }); });
    for (var k in cells) if (cells[k] > max) max = cells[k];
    var cs = 10, W = G.cols * cs + 20, H = G.rows * cs + 20, lm = Math.log(1 + max);
    var s = svg(box, W, H, "Where requests come from, " + (S.fam < 0 ? "all families" : D.families[S.fam]));
    s.classList.add("map");
    for (var key in cells) {
      var ij = key.split(","), i = +ij[0], j = +ij[1];
      s.appendChild(el("rect", { x: 10 + j * cs, y: 10 + (G.rows - 1 - i) * cs, width: cs - 1, height: cs - 1, class: "heat",
        "fill-opacity": (0.06 + 0.94 * Math.log(1 + cells[key]) / lm).toFixed(3) }));
    }
    if (S.burst && (S.fam < 0 || D.families[S.fam] === "Noise")) {
      var bx = 10 + G.burst[1] * cs + cs / 2, by = 10 + (G.rows - 1 - G.burst[0]) * cs + cs / 2;
      s.appendChild(el("circle", { cx: bx, cy: by, r: 16, class: "ring" }));
      s.appendChild(el("text", { x: bx + 22, y: by + 4, class: "mk strong" }, "BURST: " + fmt(D.findings.burst_rows)));
    }
    hover(box, s, function (x, y) {
      var j = Math.floor((x - 10) / cs), i = G.rows - 1 - Math.floor((y - 10) / cs), n = cells[i + "," + j];
      if (!n) return null;
      var lat = (G.lat0 + i * G.dlat).toFixed(3), lon = (G.lon0 + j * G.dlon).toFixed(3);
      return "<span>" + lat + ", " + lon + "</span><br><b>" + fmt(n) + "</b>";
    });
    label("c-map", S.fam < 0 ? "All families" : D.families[S.fam]);
  }

  // 05 how fast: median hours by family, one row each, every borough a dot; focus borough vs Queens
  function drawSpeed() {
    var box = root.querySelector("#c-speed"), R = D.resp, bx = D.boroughs.indexOf("Bronx"), qn = D.boroughs.indexOf("Queens");
    var focus = S.bor < 0 ? bx : S.bor, other = focus === qn ? bx : qn;
    var rows = [{ name: "All requests", v: R.borough }].concat(D.families.map(function (f, i) { return { name: f, v: R.fam_bor[i], i: i }; }));
    var W = 1000, L = 210, RR = 40, T = 46, row = 34, H = T + rows.length * row + 30;
    var lo = Math.log(0.5), hi = Math.log(1000), X = function (h) { return L + (Math.log(h) - lo) / (hi - lo) * (W - L - RR); };
    var s = svg(box, W, H, "Median hours to close by family and borough");
    [[1, "1 h"], [6, "6 h"], [24, "1 day"], [168, "1 week"], [720, "30 days"]].forEach(function (t) {
      s.appendChild(el("line", { x1: X(t[0]), x2: X(t[0]), y1: T - 12, y2: H - 26, class: "grid" }));
      s.appendChild(el("text", { x: X(t[0]), y: H - 8, "text-anchor": "middle" }, t[1]));
    });
    s.appendChild(el("circle", { cx: L, cy: 16, r: 6, class: "dot-focus" }));
    s.appendChild(el("text", { x: L + 12, y: 20, class: "ink" }, D.boroughs[focus]));
    s.appendChild(el("circle", { cx: L + 130, cy: 16, r: 6, class: "dot-other" }));
    s.appendChild(el("text", { x: L + 142, y: 20, class: "ink" }, D.boroughs[other]));
    s.appendChild(el("circle", { cx: L + 260, cy: 16, r: 4, class: "dot-rest" }));
    s.appendChild(el("text", { x: L + 270, y: 20, class: "ink" }, "Other boroughs"));
    var pts = [];
    rows.forEach(function (r, k) {
      var y = T + k * row + row / 2;
      s.appendChild(el("text", { x: L - 14, y: y + 5, "text-anchor": "end", class: "name" + (r.i === S.fam ? " sel" : "") }, r.name));
      var a = r.v[focus], b = r.v[other];
      if (a != null && b != null) s.appendChild(el("line", { x1: X(a), x2: X(b), y1: y, y2: y, class: "link" }));
      r.v.forEach(function (h, j) {
        if (h == null) return;
        var cls = j === focus ? "dot-focus" : j === other ? "dot-other" : "dot-rest";
        s.appendChild(el("circle", { cx: X(h), cy: y, r: cls === "dot-rest" ? 4 : 6.5, class: cls }));
        pts.push([X(h), y, r.name + " · " + D.boroughs[j], h]);
      });
    });
    hover(box, s, function (x, y) {
      var best = null, bd = 14;
      pts.forEach(function (p) { var d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; best = p; } });
      return best ? "<span>" + best[2] + "</span><br><b>" + hrs(best[3]) + "</b>" : null;
    });
    label("c-speed", D.boroughs[focus] + " vs " + D.boroughs[other]);
  }

  // 06 every ZIP: volume against median wait, both on log scales
  function drawZip() {
    var box = root.querySelector("#c-zip"), Z = D.zips;
    var W = 1000, L = 70, R = 20, T = 16, B = 40, H = 420;
    var nx = Z.map(function (z) { return z[2]; }), ny = Z.map(function (z) { return z[3]; });
    var x0 = Math.log(400), x1 = Math.log(Math.max.apply(null, nx) * 1.2), y0 = Math.log(Math.max(0.3, Math.min.apply(null, ny) * 0.8)), y1 = Math.log(Math.max.apply(null, ny) * 1.3);
    var X = function (v) { return L + (Math.log(v) - x0) / (x1 - x0) * (W - L - R); }, Y = function (v) { return T + (y1 - Math.log(v)) / (y1 - y0) * (H - T - B); };
    var s = svg(box, W, H, "ZIP codes: requests against median hours to close");
    [500, 1000, 2000, 5000, 10000, 20000, 50000].forEach(function (t) {
      if (Math.log(t) > x1) return;
      s.appendChild(el("line", { x1: X(t), x2: X(t), y1: T, y2: H - B, class: "grid" }));
      s.appendChild(el("text", { x: X(t), y: H - B + 18, "text-anchor": "middle" }, t >= 1000 ? t / 1000 + "k" : t));
    });
    [1, 3, 10, 30, 100, 300].forEach(function (t) {
      if (Math.log(t) < y0 || Math.log(t) > y1) return;
      s.appendChild(el("line", { x1: L, x2: W - R, y1: Y(t), y2: Y(t), class: "grid" }));
      s.appendChild(el("text", { x: L - 10, y: Y(t) + 4, "text-anchor": "end" }, t + " h"));
    });
    s.appendChild(el("text", { x: W - R, y: H - 6, "text-anchor": "end" }, "REQUESTS IN 2024"));
    var pts = Z.map(function (z) { return [X(z[2]), Y(z[3]), z]; });
    pts.sort(function (a, b) { return (a[2][1] === S.bor) - (b[2][1] === S.bor); });
    pts.forEach(function (p) {
      s.appendChild(el("circle", { cx: p[0], cy: p[1], r: 5, class: S.bor < 0 ? "zdot" : p[2][1] === S.bor ? "zdot on" : "zdot off" }));
    });
    hover(box, s, function (x, y) {
      var best = null, bd = 12;
      pts.forEach(function (p) { var d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; best = p[2]; } });
      return best ? "<span>ZIP " + best[0] + " · " + D.boroughs[best[1]] + "</span><br><b>" + fmt(best[2]) + " requests · " + hrs(best[3]) + "</b><br><span>" + best[4] + "</span>" : null;
    });
    label("c-zip", S.bor < 0 ? "All boroughs" : D.boroughs[S.bor] + " highlighted");
  }

  // 07 the burst: daily reports from the one coordinate
  function drawBurst() {
    var box = root.querySelector("#c-burst"), v = D.daily[1].reduce(function (acc, row) { return acc.map(function (x, i) { return x + row[i]; }); }, new Array(366).fill(0));
    var W = 1000, L = 60, R = 20, T = 16, B = 30, H = 220, ph = H - T - B, bw = (W - L - R) / 366, n = nice(Math.max.apply(null, v));
    var s = svg(box, W, H, "Daily reports from the burst coordinate");
    for (var t = 0; t <= n.top; t += n.step) {
      var y = T + ph - ph * t / n.top;
      s.appendChild(el("line", { x1: L, x2: W - R, y1: y, y2: y, class: "grid" }));
      s.appendChild(el("text", { x: L - 10, y: y + 4, "text-anchor": "end" }, fmt(t)));
    }
    v.forEach(function (x, i) { if (x) s.appendChild(el("rect", { x: L + i * bw, y: T + ph - ph * x / n.top, width: Math.max(bw - 0.4, 1), height: ph * x / n.top, class: "col" })); });
    var start = Date.UTC(2024, 0, 1);
    MON.forEach(function (m, i) { var d = (Date.UTC(2024, i, 1) - start) / 864e5; s.appendChild(el("text", { x: L + d * bw + 2, y: H - 8 }, m.toUpperCase())); });
    hover(box, s, function (x) {
      var i = Math.floor((x - L) / bw);
      if (i < 0 || i > 365) return null;
      var d = new Date(start + i * 864e5);
      return "<span>" + d.getUTCDate() + " " + MON[d.getUTCMonth()] + " 2024</span><br><b>" + fmt(v[i]) + "</b>";
    });
    label("c-burst", "Daily, 2024");
  }

  function summary() {
    var n = sum(cube("mb", fams(), bors(), 12));
    root.querySelector("#f-sum").textContent = "Showing " + fmt(n) + " requests: " + scope() + (S.burst ? ", burst included" : "") + ".";
  }
  function slug(x) { return x.toLowerCase().replace(/&/g, "and").replace(/[^a-z]+/g, "-").replace(/^-|-$/g, ""); }
  function saveUrl() {
    // the view is shareable: ?family=noise&borough=bronx&burst=1
    var q = new URLSearchParams(location.search);
    ["family", "borough", "burst"].forEach(function (k) { q.delete(k); });
    if (S.fam >= 0) q.set("family", slug(D.families[S.fam]));
    if (S.bor >= 0) q.set("borough", slug(D.boroughs[S.bor]));
    if (S.burst) q.set("burst", "1");
    var qs = q.toString();
    history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
  }
  function loadUrl() {
    var q = new URLSearchParams(location.search), f = q.get("family"), b = q.get("borough");
    if (f) S.fam = D.families.map(slug).indexOf(slug(f));
    if (b) S.bor = D.boroughs.map(slug).indexOf(slug(b));
    S.burst = q.get("burst") === "1";
    root.querySelector("#f-burst").checked = S.burst;
    press("fam", S.fam); press("bor", S.bor);
  }
  function draw() { drawWhat(); drawMonth(); drawWeek(); drawMap(); drawSpeed(); drawZip(); drawBurst(); summary(); saveUrl(); }
  function press(attr, v) {
    root.querySelectorAll("[data-" + attr + "]").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.getAttribute("data-" + attr) === v)); });
  }
  function setFam(f) { S.fam = f; press("fam", f); draw(); }
  function setBor(b) { S.bor = b; press("bor", b); draw(); }

  fetch(root.getAttribute("data-src")).then(function (r) { return r.json(); }).then(function (data) {
    D = data;
    root.querySelectorAll("[data-fam]").forEach(function (b) { b.addEventListener("click", function () { setFam(+b.getAttribute("data-fam")); }); });
    root.querySelectorAll("[data-bor]").forEach(function (b) { b.addEventListener("click", function () { setBor(+b.getAttribute("data-bor")); }); });
    root.querySelectorAll("[data-go-fam]").forEach(function (b) {
      b.addEventListener("click", function () {
        setFam(+b.getAttribute("data-go-fam"));
        var panel = b.closest(".cpanel"), bar = root.querySelector(".fbar");
        var y = panel.getBoundingClientRect().top + window.scrollY - (bar.offsetHeight + 84);
        window.scrollTo({ top: y, behavior: "smooth" });
      });
    });
    root.querySelector("#f-burst").addEventListener("change", function (ev) { S.burst = ev.target.checked; draw(); });
    loadUrl();
    draw();
  });
})();
