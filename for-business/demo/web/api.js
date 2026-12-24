// Talks to the server. A failed connection throws Offline; anything the server refuses throws Refused.
export class Offline extends Error {}
export class Refused extends Error { constructor(status, message) { super(message); this.status = status; } }

export function httpApi(key) {
  const call = async (path, opt = {}) => {
    let r;
    try {
      r = await fetch("/api" + path, { ...opt, credentials: "same-origin", headers: { ...(key && { Authorization: "Bearer " + key }), ...opt.headers }, signal: AbortSignal.timeout(60000) });
    } catch { throw new Offline("No connection"); }
    if (r.status >= 500) throw new Offline("The server is not answering");
    const body = await r.json().catch(() => ({}));
    if (!r.ok) throw new Refused(r.status, body.error || "The office system refused that.");
    return body;
  };
  const json = (method, body) => ({ method, body: JSON.stringify(body), headers: { "Content-Type": "application/json" } });
  return {
    form: () => call("/form"),
    putPhoto: (id, blob) => call("/photos/" + id, { method: "PUT", body: blob, headers: { "Content-Type": "image/jpeg" } }),
    putSheet: s => call("/sheets/" + s.id, json("PUT", s)),
    login: code => call("/login", json("POST", { code })),
    logout: () => call("/logout", { method: "POST" }),
    sheets: () => call("/sheets"),
    setWork: w => call("/work", json("PUT", w)),
    photoUrl: async id => "/api/photos/" + id,
  };
}
