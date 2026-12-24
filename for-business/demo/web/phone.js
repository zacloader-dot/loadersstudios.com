import { el } from "./el.js";
import { fields, missing, niceDate, today, URGENCY } from "./form.js";
import { makeSync } from "./sync.js";
import { makePdf } from "./report.js";

const uid = () => crypto.randomUUID();
const shrink = async file => {
  const u = URL.createObjectURL(file);
  try {
    const i = new Image; i.src = u; await i.decode();
    const k = Math.min(1, 1600 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement("canvas");
    c.width = Math.round(i.naturalWidth * k); c.height = Math.round(i.naturalHeight * k);
    c.getContext("2d").drawImage(i, 0, 0, c.width, c.height);
    return await new Promise((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error("empty")), "image/jpeg", .8));
  } finally { URL.revokeObjectURL(u); }
};

/** The engineer's side. `save` hands over a finished PDF; it differs between a real phone and the demo page. */
export function phoneApp(root, { form, store, api, save }) {
  const top = el("p"), title = el("h1"), main = el("main");
  root.classList.add("phone"); root.replaceChildren(el("header", {}, top, title), main);
  root.style.setProperty("--brand", form.firm.brand); root.style.setProperty("--go", form.firm.accent);
  let view = "home", sheet = null, urls = [], saving = Promise.resolve();
  const url = async id => { const p = await store.get("photos", id); if (!p) return ""; const u = URL.createObjectURL(p.blob); urls.push(u); return u; };
  const sync = makeSync(store, api, () => { if (view === "home") home(); if (view === "done") done(sheet.id); });

  const show = (name, head, ...kids) => {
    const moved = view !== name; view = name; urls.forEach(URL.revokeObjectURL); urls = [];
    top.textContent = form.firm.name; title.textContent = head; main.replaceChildren(...kids.flat(9).filter(Boolean));
    if (moved) (root.closest("[data-scroll]") || document.scrollingElement).scrollTop = 0;
  };
  const failed = el("p", { className: "err", role: "alert" });
  // Saves run one after another, so a slow early save can't land on top of a later one.
  const keep = () => { const copy = structuredClone(sheet); saving = saving.then(() => store.put("sheets", copy)).then(() => { failed.textContent = ""; }, () => { failed.textContent = "This phone could not save that. Free up some space before you carry on."; }); return saving; };

  async function home() {
    const list = (await store.all("sheets")).sort((a, b) => b.touched - a.touched);
    if (view !== "home") return;
    const slip = s => el("button", { type: "button", className: "slip", onclick: () => s.state === "draft" ? edit(s.id) : done(s.id) },
      el("b", {}, s.values.site || "No site yet"), el("span", {}, niceDate(s.values.date) + " "),
      s.state === "draft" ? el("span", {}, "Not finished") : s.state === "sent" ? el("span", { className: "sent" }, "The office has it") : el("span", { className: "wait" }, s.problem || "Waiting for signal"));
    show("home", form.title,
      el("button", { type: "button", className: "go start", onclick: start }, "Start a new sheet"),
      list.length ? el("h2", {}, "On this phone") : null, list.slice(0, 40).map(slip));
  }
  async function start() {
    const last = (await store.get("meta", "last"))?.values || {};
    sheet = { id: uid(), form: form.id, rev: 1, state: "draft", touched: Date.now(), values: { ...last, date: today() } };
    await keep(); draw();
  }
  async function edit(id) {
    sheet = await store.get("sheets", id);
    if (sheet.state !== "draft") { sheet.rev++; sheet.state = "draft"; sheet.problem = ""; await keep(); }
    draw();
  }
  const set = (id, v) => { sheet.values[id] = v; sheet.touched = Date.now(); keep(); };

  function control(f) {
    const v = sheet.values[f.id];
    if (f.type === "check") return check(f);
    if (f.type === "signature") return sign(f);
    const common = { id: "f-" + f.id, value: v ?? "", oninput: e => set(f.id, e.target.value) };
    const input = f.type === "longtext" ? el("textarea", common)
      : f.type === "choice" ? el("select", { ...common, oninput: null, onchange: e => set(f.id, e.target.value) }, ["", ...f.options].map(o => el("option", { value: o, selected: o === (v ?? "") }, o || "Choose")))
      : el("input", { ...common, type: f.type === "date" ? "date" : "text", inputMode: f.type === "number" ? "decimal" : "text", autocomplete: "off" });
    return el("label", { className: f.half ? "half" : "" }, f.unit ? `${f.label} (${f.unit})` : f.label, input);
  }
  function check(f) {
    const box = el("div", { className: "check", id: "f-" + f.id, tabIndex: -1 });
    const paint = async () => {
      const s = sheet.values[f.id] ||= { v: "" };
      const pick = v => { s.v = v; set(f.id, s); paint().then(() => box.querySelector(`[data-v=${v}]`)?.focus({ preventScroll: true })); };
      const seg = el("div", { className: "seg", role: "group", "aria-label": f.label }, [["ok", "Good"], ["bad", "Needs work"], ["na", "Not checked"]].map(([v, t]) => {
        const b = el("button", { type: "button", onclick: () => pick(v) }, t); b.dataset.v = v; b.setAttribute("aria-pressed", s.v === v); return b;
      }));
      const more = [];
      if (s.v === "bad") {
        const pics = await Promise.all((s.photos || []).map(async id => el("div", {}, el("img", { src: await url(id), alt: "Photo for " + f.label }),
          el("button", { type: "button", onclick: async () => { s.photos = s.photos.filter(p => p !== id); set(f.id, s); await saving; await store.del("photos", id); paint(); } }, "Remove"))));
        const input = el("input", { type: "file", accept: "image/*", multiple: true, onchange: async e => {
          failed.textContent = "";
          for (const file of [...e.target.files]) {
            try { const id = uid(); await store.put("photos", { id, blob: await shrink(file) }); s.photos = [...(s.photos || []), id]; set(f.id, s); }
            catch { failed.textContent = "One photo would not open. Try taking it again."; }
          }
          paint();
        } });
        more.push(
          el("label", {}, "What needs doing", el("textarea", { value: s.note || "", oninput: e => { s.note = e.target.value; set(f.id, s); } })),
          el("label", {}, "How soon", el("select", { onchange: e => { s.urgency = e.target.value; set(f.id, s); } }, [["", "Not said"], ...Object.entries(URGENCY)].map(([k, t]) => el("option", { value: k, selected: (s.urgency || "") === k }, t)))),
          pics.length ? el("div", { className: "pics" }, pics) : null, el("label", { className: "add" }, pics.length ? "Add another photo" : "Add a photo", input));
      }
      box.replaceChildren(el("p", {}, f.label), seg, ...more.filter(Boolean));
    };
    paint(); return box;
  }
  function sign(f) {
    const cv = el("canvas", { className: "sig", id: "f-" + f.id, "aria-label": f.label + ". Sign with a finger or mouse" }), cx = cv.getContext("2d"); let pen = false, wide = 0;
    const size = () => {
      const r = cv.getBoundingClientRect(); if (!r.width || r.width === wide) return; wide = r.width;
      cv.width = r.width * 2; cv.height = r.height * 2; cx.scale(2, 2); cx.lineWidth = 2.4; cx.lineCap = cx.lineJoin = "round"; cx.strokeStyle = "#12211F";
      if (sheet.values[f.id]) { const i = new Image; i.onload = () => { const k = Math.min(r.width / i.width, r.height / i.height); cx.drawImage(i, 0, 0, i.width * k, i.height * k); }; i.src = sheet.values[f.id]; }
    };
    const at = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    cv.onpointerdown = e => { pen = true; cv.setPointerCapture(e.pointerId); cx.beginPath(); cx.moveTo(...at(e)); };
    cv.onpointermove = e => { if (pen) { cx.lineTo(...at(e)); cx.stroke(); } };
    cv.onpointerup = cv.onpointercancel = () => { if (pen) { pen = false; set(f.id, cv.toDataURL("image/png")); } };
    new ResizeObserver(size).observe(cv);
    return el("div", {}, cv, el("button", { type: "button", className: "link", onclick: () => { set(f.id, ""); cx.clearRect(0, 0, cv.width, cv.height); } }, "Clear signature"));
  }
  function draw() {
    failed.textContent = "";
    show("form", form.title,
      form.sections.map(s => [el("h2", {}, s.title), el("div", { className: "fields" }, s.fields.map(control))]),
      el("div", { className: "end" }, failed, el("button", { type: "button", className: "go start", onclick: finish }, "Finish and send"),
        el("button", { type: "button", onclick: async () => { await saving; view = "home"; home(); } }, "Save and close")));
  }
  async function finish() {
    const m = missing(form, sheet);
    if (m) { failed.textContent = m.message; const f = root.querySelector("#f-" + CSS.escape(m.field)); f?.scrollIntoView({ block: "center" }); f?.focus({ preventScroll: true }); return; }
    const last = Object.fromEntries(fields(form).filter(f => f.remember).map(f => [f.id, sheet.values[f.id]]));
    await store.put("meta", { id: "last", values: last });
    sheet.state = "waiting"; sheet.touched = Date.now(); await keep();
    if (failed.textContent) { sheet.state = "draft"; return; }
    await done(sheet.id); sync();
  }
  async function done(id) {
    const s = await store.get("sheets", id); sheet = s; const err = el("p", { className: "err", role: "alert" });
    const sent = s.state === "sent";
    const share = el("button", { type: "button", onclick: async () => {
      share.disabled = true; share.textContent = "Making the PDF"; err.textContent = "";
      const made = []; try { await save(await makePdf(form, s, async pid => { const u = URL.createObjectURL((await store.get("photos", pid)).blob); made.push(u); return u; })); }
      catch (e) { if (e.name !== "AbortError") { console.error(e); err.textContent = "The PDF could not be made. Try again."; } }
      made.forEach(URL.revokeObjectURL); share.disabled = false; share.textContent = "Get the PDF";
    } }, "Get the PDF");
    show("done", s.values.site,
      el("div", { className: "tell" }, el("h2", {}, sent ? "The office has it" : "Finished and saved"),
        el("p", {}, sent ? "The report and any work found are on the office page now." : s.problem || "It's safe on this phone. It sends itself when there's signal and the app is open."),
        err, share, el("button", { type: "button", onclick: () => edit(id) }, "Change something"), el("button", { type: "button", className: "go", onclick: () => { view = "home"; home(); } }, "Back to my sheets")));
  }
  home();
  return { sync, home: () => { view = "home"; return home(); } };
}
