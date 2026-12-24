import { el } from "./el.js";
import { fields, checks, faults, niceDate, STATUSES, URGENCY } from "./form.js";
import { makePdf } from "./report.js";

const pounds = p => "£" + (p / 100).toLocaleString("en-GB", { minimumFractionDigits: p % 100 ? 2 : 0, maximumFractionDigits: 2 });
/** "1,250", "£80.50" to pence. "" clears it. Anything else is null, meaning refuse. */
export const toPence = t => { const s = String(t).replace(/[£,\s]/g, ""); return s === "" ? "" : /^\d{1,7}(\.\d{1,2})?$/.test(s) ? Math.round(s * 100) : null; };
const cell = v => { const s = String(v ?? ""); return '"' + (/^[=+\-@\t\r]/.test(s) ? "'" + s : s).replace(/"/g, '""') + '"'; };
const csv = rows => "\ufeff" + rows.map(r => r.map(cell).join(",")).join("\r\n");

/** The office's side: work to quote for, and every report. */
export function officeApp(root, { form: current, api, save }) {
  const count = el("p"), tabs = el("div", { className: "tabs", role: "tablist" }), pane = el("div", { className: "pane" });
  root.classList.add("office"); root.replaceChildren(el("header", {}, el("h1", {}, current.firm.name), count), tabs, pane);
  root.style.setProperty("--brand", current.firm.brand); root.style.setProperty("--go", current.firm.accent);
  let data = [], tab = "work", open = null, find = "", filter = "live", seen = null, saves = 0;
  const said = el("p", { className: "err", role: "alert" });

  const jobs = () => data.flatMap(r => faults(r.form, r.sheet).map(f => ({ ...f, r, key: r.sheet.id + f.field, status: "new", pence: null, ...r.work?.[f.field] })));
  const hit = (...t) => t.join(" ").toLowerCase().includes(find.trim().toLowerCase());

  async function refresh() {
    const before = saves;
    try { const got = (await api.sheets()).sheets; if (before !== saves) return refresh(); data = got; said.textContent = ""; } catch (e) { said.textContent = e.message; }
    const keys = jobs().map(j => j.key), fresh = seen ? keys.filter(k => !seen.has(k)) : []; seen = new Set([...(seen || []), ...keys]);
    // Don't redraw under somebody who is typing.
    if (!pane.contains(document.activeElement) || !/INPUT|SELECT/.test(document.activeElement.tagName)) draw(fresh); else heads();
  }
  function heads() {
    const n = jobs().filter(j => j.status === "new").length;
    count.textContent = `${data.length} ${data.length === 1 ? "report" : "reports"}`;
    tabs.replaceChildren(...[["work", `Work to quote (${n})`], ["reports", "Reports"]].map(([k, t]) => {
      const b = el("button", { type: "button", role: "tab", onclick: () => { tab = k; open = null; find = ""; draw(); } }, t); b.setAttribute("aria-selected", tab === k); return b;
    }));
  }
  function draw(fresh = []) { heads(); pane.replaceChildren(said, ...[open ? report() : tab === "work" ? work(fresh) : reports()].flat(9)); }

  function search(redraw, label) { return el("input", { type: "search", placeholder: label, "aria-label": label, value: find, oninput: e => { find = e.target.value; redraw(); } }); }

  function work(fresh) {
    const box = el("div"), sum = el("div", { className: "sum" });
    const totals = () => {
      const all = jobs(), add = s => all.filter(j => s.includes(j.status)).reduce((t, j) => t + (j.pence || 0), 0);
      sum.replaceChildren(el("p", {}, el("b", {}, String(all.filter(j => j.status === "new").length)), "waiting for a quote"), el("p", {}, el("b", {}, pounds(add(["quoted"]))), "quoted, no answer yet"), el("p", {}, el("b", {}, pounds(add(["won", "done"]))), "won"));
    };
    const list = () => {
      const rank = { now: 0, soon: 1, next: 2, "": 3 }, order = { new: 0, quoted: 1, won: 2, done: 3, no: 4 };
      const js = jobs().filter(j => (filter === "all" || (filter === "live" ? !["done", "no"].includes(j.status) : j.status === filter)) && hit(j.label, j.note, j.r.sheet.values.site, j.r.sheet.values.engineer, j.r.sheet.values.job))
        .sort((a, b) => order[a.status] - order[b.status] || rank[a.urgency] - rank[b.urgency] || b.r.received - a.r.received);
      box.replaceChildren(...(js.length ? js.map(j => job(j, fresh, () => { totals(); heads(); })) : [el("p", { className: "empty" }, find || filter !== "live" ? "Nothing matches." : "No work waiting. Anything an engineer marks as needing work turns up here.")]));
    };
    totals(); list();
    const pick = el("select", { "aria-label": "Show", onchange: e => { filter = e.target.value; list(); } }, [["live", "Still open"], ["all", "Everything"], ...Object.entries(STATUSES)].map(([k, t]) => el("option", { value: k, selected: k === filter }, t)));
    const out = el("button", { type: "button", onclick: () => save({ name: "Work found.csv", blob: new Blob([csv([["Site", "Job", "Date", "Engineer", "Check", "What needs doing", "How soon", "Status", "Amount"], ...jobs().map(j => { const v = j.r.sheet.values; return [v.site, v.job, v.date, v.engineer, j.label, j.note, URGENCY[j.urgency] || "", STATUSES[j.status], j.pence == null ? "" : (j.pence / 100).toFixed(2)]; })])], { type: "text/csv" }) }).catch(() => {}) }, "Spreadsheet");
    return [sum, el("div", { className: "tools" }, search(list, "Find a site, job or engineer"), pick, out), box];
  }
  function job(j, fresh, changed) {
    const v = j.r.sheet.values, err = el("p", { className: "err", role: "alert" });
    const store = async part => {
      const next = { status: j.status, pence: j.pence, ...part };
      try { await api.setWork({ sheet: j.r.sheet.id, field: j.field, ...next }); saves++; Object.assign(j, next);
        for (const r of new Set([j.r, ...data.filter(r => r.sheet.id === j.r.sheet.id)])) (r.work ||= {})[j.field] = next; // a refresh may have replaced the list since this row was drawn
        err.textContent = ""; }
      catch (e) { err.textContent = "Not saved. " + e.message; }
      status.value = j.status; row.classList.toggle("off", ["done", "no"].includes(j.status)); changed();
    };
    const status = el("select", { onchange: e => store({ status: e.target.value }) }, Object.entries(STATUSES).map(([k, t]) => el("option", { value: k, selected: k === j.status }, t)));
    const money = el("input", { inputMode: "decimal", autocomplete: "off", value: j.pence == null ? "" : (j.pence / 100).toFixed(j.pence % 100 ? 2 : 0), onchange: e => {
      const p = toPence(e.target.value); if (p === null) { err.textContent = "Type an amount like 250 or 82.50."; return; }
      store({ pence: p === "" ? null : p, ...(p !== "" && j.status === "new" && { status: "quoted" }) });
    } });
    const pic = j.photos[0] ? el("img", { alt: "Photo of " + j.label }) : el("div", { className: "none" }, "No photo");
    if (j.photos[0]) api.photoUrl(j.photos[0]).then(u => { pic.src = u; });
    const row = el("div", { className: "job" + (["done", "no"].includes(j.status) ? " off" : "") + (fresh.includes(j.key) ? " new" : "") }, pic,
      el("div", {}, el("h3", {}, v.site || "No site"), el("p", { className: "note" }, j.note), el("p", {}, `${j.label}. Marked by ${v.engineer || "an engineer"} on ${niceDate(v.date)}.`),
        j.urgency ? el("p", { className: j.urgency === "now" ? "urgent" : "" }, j.urgency === "now" ? "Needs doing now" : URGENCY[j.urgency]) : null, el("button", { type: "button", className: "link", onclick: () => { open = j.r; draw(); } }, "Open the report")),
      el("form", { onsubmit: e => { e.preventDefault(); money.blur(); } }, el("label", {}, "Where it's up to", status), el("label", {}, "Your price (£)", money), err));
    return row;
  }
  function reports() {
    const box = el("div"), list = () => {
      const rs = data.filter(r => hit(...Object.values(r.sheet.values).filter(x => typeof x === "string" && !x.startsWith("data:")))).sort((a, b) => b.received - a.received);
      box.replaceChildren(...(rs.length ? rs.map(r => { const n = faults(r.form, r.sheet).length, v = r.sheet.values;
        return el("button", { type: "button", className: "rep", onclick: () => { open = r; draw(); } }, el("b", {}, v.site || "No site"), el("span", { className: n ? "bad" : "ok" }, n ? `${n} to fix` : "All good"), el("span", {}, `${niceDate(v.date)}, ${v.engineer || "no name"}${v.job ? ", job " + v.job : ""}`)); })
        : [el("p", { className: "empty" }, "No reports found.")]));
    }; list();
    const plain = fields(current).filter(f => ["text", "number", "date", "choice", "longtext", "check"].includes(f.type));
    const out = el("button", { type: "button", onclick: () => save({ name: "Reports.csv", blob: new Blob([csv([plain.map(f => f.label), ...data.map(r => plain.map(f => { const x = r.sheet.values[f.id]; return f.type === "check" ? { ok: "Good", bad: "Needs work", na: "Not checked" }[x?.v] || "" : x; }))])], { type: "text/csv" }) }).catch(() => {}) }, "Spreadsheet");
    return [el("div", { className: "tools" }, search(list, "Find a site, job, engineer or date"), out), box];
  }
  function report() {
    const { form, sheet } = open, v = sheet.values, fs = faults(form, sheet), cs = checks(form), err = el("p", { className: "err", role: "alert" });
    const pdf = el("button", { type: "button", className: "go", onclick: async () => { pdf.disabled = true; pdf.textContent = "Making the PDF"; err.textContent = ""; try { await save(await makePdf(form, sheet, api.photoUrl)); } catch (e) { if (e.name !== "AbortError") { console.error(e); err.textContent = "The PDF could not be made. Try again."; } } pdf.disabled = false; pdf.textContent = "Get the PDF"; } }, "Get the PDF");
    const pics = ids => el("div", { className: "pics" }, ids.map(id => { const i = el("img", { alt: "Photo from the visit" }); api.photoUrl(id).then(u => { i.src = u; }); return i; }));
    return [el("div", { className: "sheet" }, el("div", { className: "tools" }, el("button", { type: "button", onclick: () => { open = null; draw(); } }, "Back"), pdf), err,
      el("h2", {}, v.site || form.report), cs.length ? el("p", { className: "verdict" + (fs.length ? " bad" : "") }, fs.length ? `${fs.length} ${fs.length === 1 ? "thing needs" : "things need"} work` : "Nothing marked as needing work") : null,
      form.sections.map(s => {
        const plain = s.fields.filter(f => ["text", "date", "number", "choice"].includes(f.type)), list = s.fields.filter(f => f.type === "check"), long = s.fields.filter(f => f.type === "longtext" && v[f.id]), sig = s.fields.filter(f => f.type === "signature" && v[f.id]);
        if (!plain.length && !list.length && !long.length && !sig.length) return null;
        return [el("h3", {}, s.title), plain.length ? el("dl", {}, plain.map(f => el("div", {}, el("dt", {}, f.label), el("dd", {}, f.type === "date" ? niceDate(v[f.id]) : v[f.id] ? `${v[f.id]}${f.unit ? " " + f.unit : ""}` : "Not given")))) : null,
          list.length ? el("ul", {}, list.map(f => { const a = v[f.id]?.v; return el("li", {}, f.label, el("b", { className: a }, { ok: "Good", bad: "Needs work", na: "Not checked" }[a] || "Not filled in")); })) : null,
          long.map(f => el("p", {}, v[f.id])), sig.map(f => el("img", { className: "sign", src: v[f.id], alt: f.label }))];
      }), fs.map(f => [el("h3", {}, f.label), el("p", {}, f.note), f.photos.length ? pics(f.photos) : null]))];
  }
  refresh();
  return { refresh };
}
