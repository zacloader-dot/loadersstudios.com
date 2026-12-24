/** Small element helper. Text always goes in as text, never as markup. */
export function el(tag, props = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v == null || v === false) continue;
    if (k in n && k !== "list") n[k] = v; else n.setAttribute(k, v === true ? "" : v);
  }
  n.append(...kids.flat(9).filter(k => k != null && k !== false));
  return n;
}
