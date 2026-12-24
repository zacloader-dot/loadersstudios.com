// Where a phone keeps its sheets and photos until the office has them.
// IndexedDB holds photos as files, so a sheet with thirty photos is fine.
const wrap = r => new Promise((ok, no) => { r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });

export async function openStore(name) {
  const req = indexedDB.open(name, 1);
  req.onupgradeneeded = () => ["sheets", "photos", "meta"].forEach(s => req.result.createObjectStore(s, { keyPath: "id" }));
  const db = await wrap(req);
  navigator.storage?.persist?.().catch(() => {});
  const run = (store, mode, fn) => new Promise((ok, no) => {
    const tx = db.transaction(store, mode), r = fn(tx.objectStore(store));
    tx.oncomplete = () => ok(r.result); tx.onerror = tx.onabort = () => no(tx.error);
  });
  return {
    get: (s, id) => run(s, "readonly", o => o.get(id)),
    all: s => run(s, "readonly", o => o.getAll()),
    put: (s, v) => run(s, "readwrite", o => o.put(v)),
    del: (s, id) => run(s, "readwrite", o => o.delete(id)),
  };
}

export function memoryStore() {
  const d = { sheets: new Map, photos: new Map, meta: new Map };
  return {
    get: async (s, id) => structuredClone(d[s].get(id)),
    all: async s => [...d[s].values()].map(v => structuredClone(v)),
    put: async (s, v) => void d[s].set(v.id, structuredClone(v)),
    del: async (s, id) => void d[s].delete(id),
  };
}
