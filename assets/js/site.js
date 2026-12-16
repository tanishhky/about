// Progressive enhancement only: every page works without this file.
(function () {
  var root = document.documentElement;

  function stored() {
    try { return localStorage.getItem("theme"); } catch (e) { return null; }
  }
  function store(v) {
    try { localStorage.setItem("theme", v); } catch (e) { /* private mode: ignore */ }
  }
  function current() {
    var t = root.getAttribute("data-theme");
    if (t === "light" || t === "dark") return t;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  var toggle = document.querySelector(".theme-toggle");
  if (toggle) {
    var sync = function () {
      toggle.setAttribute("aria-label", current() === "dark" ? "Switch to light theme" : "Switch to dark theme");
    };
    sync();
    toggle.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      store(next);
      sync();
    });
  }
  if (!stored()) root.removeAttribute("data-theme");

  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var src = document.getElementById(btn.getAttribute("data-copy"));
      if (!src) return;
      var text = src.textContent;
      var done = function () {
        var old = btn.textContent;
        btn.textContent = "Copied";
        setTimeout(function () { btn.textContent = old; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {});
      } else {
        var ta = document.createElement("textarea");
        ta.value = text; document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); done(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });
  // Analytics: GA runs on every page, but it cannot see inside a PDF or follow a
  // visitor off the site, so record which papers get opened and which repos,
  // SSRN pages and profiles get clicked. Custom names avoid double counting with
  // GA's own enhanced-measurement events.
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest ? ev.target.closest("a[href]") : null;
    if (!a || typeof window.gtag !== "function") return;
    var url = a.href;
    var name = null;
    if (/\.pdf($|[?#])/i.test(url)) name = "pdf_open";
    else if (/github\.com/i.test(url)) name = "github_click";
    else if (/ssrn\.com/i.test(url)) name = "ssrn_click";
    else if (/linkedin\.com/i.test(url)) name = "linkedin_click";
    else if (/^mailto:/i.test(url)) name = "email_click";
    if (!name) return;
    window.gtag("event", name, {
      link_url: url,
      link_text: (a.textContent || "").trim().slice(0, 100),
      page_path: location.pathname
    });
  });
  // Case-study price charts: a crosshair and the close for the date under the pointer.
  document.querySelectorAll(".case-chart").forEach(function (box) {
    var svg = box.querySelector("svg.cc[data-span]");
    var src = box.querySelector(".cc-data");
    var tip = box.querySelector(".cc-tip");
    if (!svg || !src || !tip) return;
    var rows = JSON.parse(src.textContent);
    var d = svg.dataset, L = +d.l, pw = +d.pw, T = +d.t, ph = +d.ph, y0 = +d.y0, y1 = +d.y1, span = +d.span, W = +d.w;
    var t0 = Date.parse(d.start + "T00:00:00Z");
    var xs = rows.map(function (r) { return L + (Date.parse(r[0] + "T00:00:00Z") - t0) / 864e5 / span * pw; });
    var xh = svg.querySelector(".xh"), xd = svg.querySelector(".xd"), area = svg.querySelector(".hit-area");
    var mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    var hide = function () { xh.setAttribute("visibility", "hidden"); xd.setAttribute("visibility", "hidden"); tip.hidden = true; };
    var show = function (ev) {
      var box2 = svg.getBoundingClientRect();
      var k = W / box2.width;
      var x = (ev.clientX - box2.left) * k;
      var i = 0, best = Infinity;
      for (var j = 0; j < xs.length; j++) { var dd = Math.abs(xs[j] - x); if (dd < best) { best = dd; i = j; } }
      if (best > 12) { hide(); return; }
      var r = rows[i], px = xs[i], py = T + (y1 - r[1]) / (y1 - y0) * ph;
      xh.setAttribute("x1", px); xh.setAttribute("x2", px); xh.setAttribute("visibility", "visible");
      xd.setAttribute("cx", px); xd.setAttribute("cy", py); xd.setAttribute("visibility", "visible");
      var p = r[0].split("-");
      tip.innerHTML = "<span>" + (+p[2]) + " " + mon[+p[1] - 1] + " " + p[0] + "</span><br><b>" + r[1].toFixed(2) + "</b>";
      tip.hidden = false;
      var ob = box.getBoundingClientRect();
      var vx = box2.left - ob.left + px / k, vy = box2.top - ob.top + py / k;
      var left = vx + 12;
      if (left + tip.offsetWidth > box.clientWidth) left = vx - tip.offsetWidth - 12;
      tip.style.left = (left + box.scrollLeft) + "px"; tip.style.top = Math.max(0, vy - 50) + "px";
    };
    area.addEventListener("pointermove", show);
    area.addEventListener("pointerleave", hide);
  });
  // Charts whose marks carry data-tip text: show it beside the pointer.
  document.querySelectorAll(".br-chart").forEach(function (box) {
    var tip = box.querySelector(".cc-tip");
    if (!tip) return;
    box.addEventListener("pointermove", function (ev) {
      var t = ev.target.closest("[data-tip]");
      if (!t) { tip.hidden = true; return; }
      var b = box.getBoundingClientRect(), x = ev.clientX - b.left + box.scrollLeft, y = ev.clientY - b.top;
      tip.textContent = t.getAttribute("data-tip"); tip.hidden = false;
      var left = x + 14;
      if (left + tip.offsetWidth > box.clientWidth + box.scrollLeft) left = x - tip.offsetWidth - 14;
      tip.style.left = left + "px"; tip.style.top = Math.max(0, y - 40) + "px";
    });
    box.addEventListener("pointerleave", function () { tip.hidden = true; });
  });
  // Owner opt-out: ?notrack=1 turns Google Analytics off in this browser (the flag is
  // read in <head> before GA loads), ?notrack=0 turns it back on. Say which, briefly.
  var nt = /[?&]notrack=([01])(&|$)/.exec(location.search);
  if (nt) {
    var note = document.createElement("div");
    note.setAttribute("role", "status");
    note.textContent = nt[1] === "1" ? "Analytics is now off in this browser." : "Analytics is back on in this browser.";
    note.style.cssText = "position:fixed;left:50%;bottom:20px;transform:translateX(-50%);z-index:50;" +
      "padding:10px 16px;border-radius:8px;background:var(--ink);color:var(--bg);font:500 14px/1.3 Inter,system-ui,sans-serif;";
    document.body.appendChild(note);
    setTimeout(function () { note.remove(); }, 4000);
  }
})();
