// What a form means. Shared by the phone, the office page, the PDF and the server.
export const fields = form => form.sections.flatMap(s => s.fields);
export const checks = form => fields(form).filter(f => f.type === "check");
export const STATUSES = { new: "To quote", quoted: "Quoted", won: "Won", done: "Done", no: "Not needed" };
export const URGENCY = { now: "Now", soon: "Within a month", next: "By next visit" };

/** Photo ids a sheet refers to. */
export const photoIds = sheet => Object.values(sheet.values).flatMap(v => (v && v.photos) || []);

/** Each check marked "bad" is one piece of work the firm could quote for. */
export const faults = (form, sheet) => checks(form)
  .filter(f => sheet.values[f.id]?.v === "bad")
  .map(f => ({ field: f.id, label: f.label, note: sheet.values[f.id].note || "", urgency: sheet.values[f.id].urgency || "", photos: sheet.values[f.id].photos || [] }));

/** The first thing stopping a sheet being finished, or null. */
export function missing(form, sheet) {
  for (const f of fields(form)) {
    const v = sheet.values[f.id];
    if (f.required && !String(v ?? "").trim()) return { field: f.id, message: `Fill in "${f.label}" first.` };
    if (f.type === "check" && !v?.v) return { field: f.id, message: `Answer "${f.label}" first.` };
    if (f.type === "check" && v.v === "bad" && !v.note?.trim()) return { field: f.id, message: `Say what needs doing for "${f.label}".` };
  }
  return null;
}
export const niceDate = d => /^\d{4}-\d\d-\d\d$/.test(d || "") ? new Date(d + "T12:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : "No date";
export const today = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
