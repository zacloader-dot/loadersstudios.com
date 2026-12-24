/** Hand a finished file to the phone's share sheet, or download it. */
export async function save({ name, blob }) {
  const file = new File([blob], name, { type: blob.type });
  if (matchMedia("(pointer:coarse)").matches && navigator.canShare?.({ files: [file] })) return navigator.share({ files: [file], title: name });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
