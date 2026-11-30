// Loaders Studios - scroll scenes. Sets --p (0 to 1) on each [data-scene] as it
// scrolls past, and data-step on stepped scenes. Does nothing when the person
// has asked for reduced motion, so the page stays in its finished state.
(function () {
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  document.documentElement.classList.add("js");

  var scenes = Array.prototype.slice.call(document.querySelectorAll("[data-scene]"));
  var ticking = false;

  function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }

  function update() {
    ticking = false;
    var vh = window.innerHeight;
    scenes.forEach(function (el) {
      var r = el.getBoundingClientRect();
      var kind = el.getAttribute("data-scene");
      var p;
      if (kind === "sticky") p = clamp(-r.top / Math.max(1, r.height - vh));
      else if (kind === "leave") p = clamp(-r.top / Math.max(1, r.height * 0.8));
      else p = clamp((vh - r.top) / (vh * 0.9));
      el.style.setProperty("--p", p.toFixed(4));
      var steps = el.getAttribute("data-steps");
      if (steps) el.setAttribute("data-step", String(Math.min(Number(steps) - 1, Math.floor(p * Number(steps)))));
    });
  }

  function onScroll() {
    if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  update();
})();
