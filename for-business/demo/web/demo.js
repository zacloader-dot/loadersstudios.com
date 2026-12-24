// The real phone app and the real office page, joined by a pretend server that lives in this page.
import { phoneApp } from "./phone.js";
import { officeApp } from "./office.js";
import { memoryStore } from "./store.js";
import { Offline } from "./api.js";
import { save as download } from "./save.js";

const $ = id => document.getElementById(id);
const form = await (await fetch(new URL("form.json", import.meta.url))).json();
const roof = await (await fetch(new URL("roof.jpg", import.meta.url))).blob();
const day = n => { const d = new Date(Date.now() - n * 864e5); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
const ok = { v: "ok" }, uid = () => crypto.randomUUID(), ROOF = uid();
const photos = new Map([[ROOF, URL.createObjectURL(roof)]]), sheets = new Map;
const seed = (n, site, job, engineer, nums, bad, work = {}, notes = "") => {
  const id = uid(), [pressure, flow, ret, room] = nums;
  const values = { site, job, engineer, date: day(n), pressure, flow, return: ret, room, access: ok, pumps: ok, leaks: ok, insulation: ok, openings: ok, tidy: ok, notes, signature: "", ...bad };
  sheets.set(id, { sheet: { id, rev: 1, values }, form, received: Date.now() - n * 864e5, work });
};
const bad = (note, urgency, photos = []) => ({ v: "bad", note, urgency, photos });
seed(1, "Block B, Example Wharf", "1042", "A. Sample", ["1.6", "70", "58", "24"], { openings: bad("Openings not sealed where the pipes leave the roof riser. Rain can get in. Needs sealing around each pipe.", "now", [ROOF]) });
seed(3, "Sample Street Primary", "1039", "B. Tester", ["1.4", "72", "60", "26"], { pumps: bad("Number 2 pump is noisy on start-up. Bearings worn. Recommend replacing the pump head.", "soon") }, { pumps: { status: "quoted", pence: 68000 } });
seed(6, "Placeholder House", "1031", "A. Sample", ["1.5", "68", "55", "23"], {});
seed(9, "Mock Lane Leisure Centre", "1027", "B. Tester", ["1.1", "74", "61", "29"], { leaks: bad("Weeping flange on the return header. Gasket needs changing at the next shutdown.", "next"), insulation: bad("About 3 metres of lagging missing on the flow pipe.", "soon") }, { leaks: { status: "won", pence: 24000 } });

let office;
const signal = () => { if ($("nosignal").checked) throw new Offline("No signal"); };
const pause = () => new Promise(r => setTimeout(r, 250));
const api = {
  putPhoto: async (id, blob) => { signal(); photos.set(id, URL.createObjectURL(blob)); },
  putSheet: async s => { await pause(); signal(); const was = sheets.get(s.id); sheets.set(s.id, { sheet: structuredClone({ id: s.id, rev: s.rev, values: s.values }), form, received: was?.received || Date.now(), work: was?.work || {} }); office.refresh(); },
  sheets: async () => ({ sheets: [...sheets.values()] }),
  setWork: async w => { sheets.get(w.sheet).work[w.field] = { status: w.status, pence: w.pence }; },
  photoUrl: async id => photos.get(id),
};
let inPage; Promise.resolve(globalThis.claude?.use?.("downloads")).then(d => { inPage = d; }).catch(() => {});
const save = async f => { if (globalThis.claude?.use) { inPage ??= await claude.use("downloads"); if (!inPage) throw new Error("no downloads here"); return inPage.save({ filename: f.name, data: f.blob }).catch(e => { if (!/declin|cancel|denied/i.test(e.code || e.name || "")) throw e; }); } return download(f); };

office = officeApp($("office"), { form, api, save });
const store = memoryStore();
await store.put("sheets", { id: uid(), form: form.id, rev: 1, state: "draft", touched: Date.now(), values: { site: "Pretend Road Health Centre", job: "1046", date: day(0), engineer: "A. Sample", pressure: "1.3", flow: "71", return: "59", room: "25", access: ok, pumps: ok, leaks: bad("Isolation valve on the cold feed is weeping. Needs a new valve.", "now"), insulation: ok, openings: ok, tidy: ok, notes: "Next visit is due in three months.", signature: "" } });
const phone = phoneApp($("phone"), { form, store, api, save });
$("nosignal").onchange = () => { if (!$("nosignal").checked) phone.sync(); };
const both = document.querySelector(".both"), picks = [...document.querySelectorAll("[data-to]")];
picks.forEach(b => b.onclick = () => { both.dataset.show = b.dataset.to; picks.forEach(x => x.setAttribute("aria-pressed", x === b)); scrollTo(0, 0); });
