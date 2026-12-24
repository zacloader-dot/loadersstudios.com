// The finished report as an A4 PDF. The layout follows the form, so a new customer needs no new code here.
import { REGULAR, BOLD } from "../lib/fonts.js";
import { fields, checks, faults, niceDate, URGENCY } from "./form.js";

let loading;
const jspdf = () => loading ??= new Promise((ok, no) => {
  if (globalThis.jspdf) return ok(globalThis.jspdf);
  const s = document.createElement("script");
  s.src = new URL("../lib/jspdf.js", import.meta.url); s.onload = () => ok(globalThis.jspdf); s.onerror = () => { loading = null; no(new Error("The PDF maker did not load.")); };
  document.head.append(s);
});
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const load = src => new Promise((ok, no) => { const i = new Image; i.onload = () => ok(i); i.onerror = () => no(new Error("A photo would not open.")); i.src = src; });
const asJpeg = img => { const c = document.createElement("canvas"); c.width = img.naturalWidth; c.height = img.naturalHeight; c.getContext("2d").drawImage(img, 0, 0); return c.toDataURL("image/jpeg", .85); };

export async function makePdf(form, sheet, photoUrl) {
  const { jsPDF } = await jspdf(), d = new jsPDF({ unit: "mm", format: "a4", compress: true });
  d.addFileToVFS("r.ttf", REGULAR).addFont("r.ttf", "O", "normal"); d.addFileToVFS("b.ttf", BOLD).addFont("b.ttf", "O", "bold");
  const ink = [18, 33, 31], soft = [77, 96, 93], line = [203, 214, 211], bad = [138, 50, 8], good = [18, 85, 50];
  const L = 18, R = 192, W = R - L, v = sheet.values; let y;
  const font = (size, bold) => d.setFont("O", bold ? "bold" : "normal").setFontSize(size);
  const text = (t, x, Y, size, bold, colour = ink, o) => { font(size, bold); d.setTextColor(...colour); d.text(t, x, Y, o); };
  const wrap = (t, w, size, bold) => { font(size, bold); return d.splitTextToSize(String(t), w); };
  const need = h => { if (y + h > 276) { d.addPage(); y = 22; } };
  const para = (t, x, w) => { for (const l of wrap(t, w, 11)) { need(6); text(l, x, y, 11); y += 5.4; } };

  d.setFillColor(...rgb(form.firm.brand)).rect(0, 0, 210, 44, "F"); d.setFillColor(...rgb(form.firm.accent)).rect(0, 44, 210, 1.4, "F");
  text(form.firm.name, L, 14, 12, 1, [255, 255, 255]);
  if (form.firm.logo) { const i = await load(form.firm.logo), k = Math.min(44 / i.naturalWidth, 20 / i.naturalHeight), w = i.naturalWidth * k, h = i.naturalHeight * k; d.setFillColor(255, 255, 255).roundedRect(R - w - 6, 9, w + 6, h + 6, 2, 2, "F"); d.addImage(form.firm.logo, "PNG", R - w - 3, 12, w, h); }
  text(form.report, L, 28, 24, 1, [255, 255, 255]); text(niceDate(v.date), L, 37, 11, 0, [222, 234, 231]);

  const all = fields(form), head = form.headline.map(id => all.find(f => f.id === id)), col = W / head.length; y = 56;
  let tall = 1;
  head.forEach((f, i) => { const ls = wrap(v[f.id] || "Not given", col - 5, 12, 1); tall = Math.max(tall, ls.length); text(f.label, L + i * col, y, 9.5, 0, soft); text(ls, L + i * col, y + 6, 12, 1); });
  y += 12 + tall * 5;

  const cs = checks(form), fs = faults(form, sheet), ok = cs.filter(f => v[f.id]?.v === "ok").length;
  if (cs.length) {
    d.setFillColor(...(fs.length ? [255, 227, 211] : [221, 240, 228])).roundedRect(L, y, W, 17, 3, 3, "F"); const c = fs.length ? bad : good;
    text(fs.length ? `${fs.length} ${fs.length === 1 ? "thing needs" : "things need"} work` : ok === cs.length ? "Everything checked is in good order" : "Nothing marked as needing work", L + 7, y + 10.8, 15, 1, c);
    text(`${ok} of ${cs.length} checks good`, R - 7, y + 10.6, 11, 0, c, { align: "right" }); y += 28;
  }
  for (const s of form.sections) {
    const plain = s.fields.filter(f => ["text", "number", "choice", "date"].includes(f.type) && !form.headline.includes(f.id) && f.id !== "date");
    if (plain.length) {
      need(24); text(s.title, L, y, 14, 1); y += 8;
      for (let i = 0; i < plain.length; i += 4) {
        need(16); let h = 1;
        plain.slice(i, i + 4).forEach((f, k) => { const x = L + k * W / 4, val = v[f.id] ? `${v[f.id]}${f.unit ? " " + f.unit : ""}` : "Not taken", ls = wrap(val, W / 4 - 4, 13, 1); h = Math.max(h, ls.length); text(f.label, x, y, 9.5, 0, soft); text(ls, x, y + 6.5, 13, 1); });
        y += 11 + h * 5.6;
      }
    }
    const list = s.fields.filter(f => f.type === "check");
    if (list.length) {
      need(24); text(s.title, L, y, 14, 1); y += 4;
      for (const f of list) {
        const ls = wrap(f.label, W - 45, 11), h = 4.6 + ls.length * 5.2; need(h); d.setDrawColor(...line).setLineWidth(.25).line(L, y, R, y); text(ls, L, y + 6.4, 11);
        const a = v[f.id]?.v; text({ ok: "Good", bad: "Needs work", na: "Not checked" }[a] || "Not filled in", R, y + 6.4, 11, 1, a === "bad" ? bad : a === "ok" ? good : soft, { align: "right" }); y += h;
      }
      d.line(L, y, R, y); y += 12;
    }
  }
  for (const f of fs) {
    need(30); text(wrap(f.label, W, 13, 1), L, y, 13, 1); y += 6 * wrap(f.label, W, 13, 1).length;
    if (f.urgency) { text("Needs doing: " + URGENCY[f.urgency].toLowerCase(), L, y, 11, 0, bad); y += 6; }
    para(f.note, L, W); y += 2;
    const pics = []; for (const id of f.photos) { const i = await load(await photoUrl(id)); const w = 84, h = Math.min(80, w * i.naturalHeight / i.naturalWidth); pics.push({ i, w: h * i.naturalWidth / i.naturalHeight, h }); }
    for (let k = 0; k < pics.length; k += 2) { const row = pics.slice(k, k + 2), h = Math.max(...row.map(p => p.h)); need(h + 5); row.forEach((p, j) => d.addImage(asJpeg(p.i), "JPEG", L + j * 90, y, p.w, p.h)); y += h + 5; }
    y += 7;
  }
  for (const f of all.filter(f => f.type === "longtext" && v[f.id])) { need(18); text(f.label, L, y, 13, 1); y += 7; para(v[f.id], L, W); y += 7; }
  for (const f of all.filter(f => f.type === "signature" && v[f.id])) { need(34); const i = await load(v[f.id]); text(f.label, L, y, 9.5, 0, soft); const h = Math.min(24, 56 * i.naturalHeight / i.naturalWidth); d.addImage(v[f.id], "PNG", L, y + 2, h * i.naturalWidth / i.naturalHeight, h); y += h + 10; }
  const n = d.getNumberOfPages();
  for (let i = 1; i <= n; i++) { d.setPage(i); text(form.footer || form.firm.name, L, 288, 9, 0, soft); text(`Page ${i} of ${n}`, R, 288, 9, 0, soft, { align: "right" }); }
  const name = `${form.report} ${v.job || v.site || ""} ${v.date || ""}.pdf`.replace(/[\\/:*?"<>|\s]+/g, " ");
  return { name, pages: n, blob: d.output("blob") };
}
