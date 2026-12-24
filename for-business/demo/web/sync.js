import { photoIds } from "./form.js";
import { Offline } from "./api.js";

/** Send every finished sheet. Photos go first, so the office never gets a sheet with holes in it.
 *  Safe to call at any time and to repeat: the server treats a second copy as the same sheet. */
export function makeSync(store, api, changed = () => {}) {
  let running = null, again = false;
  const pass = async () => {
    for (const { id } of (await store.all("sheets")).filter(s => s.state === "waiting")) {
      const sheet = await store.get("sheets", id);
      try {
        for (const pid of photoIds(sheet)) {
          const p = await store.get("photos", pid);
          if (p && !p.sent) { await api.putPhoto(pid, p.blob); await store.put("photos", { ...p, sent: true }); }
        }
        const { state, problem, ...body } = sheet;
        await api.putSheet(body);
        // The engineer may have reopened it while it was going. Only this copy counts as sent.
        const now = await store.get("sheets", id);
        if (now && now.rev === sheet.rev && now.state === "waiting") await store.put("sheets", { ...now, state: "sent", problem: "" });
      } catch (e) {
        if (e instanceof Offline) return;
        const now = await store.get("sheets", id);
        if (now?.state === "waiting") await store.put("sheets", { ...now, problem: e.message || "This one would not send." });
      }
      changed();
    }
  };
  return function sync() {
    if (running) { again = true; return running; }
    running = (async () => { do { again = false; await pass(); } while (again); })().finally(() => { running = null; changed(); });
    return running;
  };
}
