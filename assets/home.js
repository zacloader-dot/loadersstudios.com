// The poster is the first frame. Let it paint without competing with the
// full clip. The original script owns canvas sizing, timing and all drawing.
{
  const film = new URL(document.currentScript.dataset.filmSrc, document.baseURI);
  const menu = document.querySelector('.menu');
  const summary = menu.querySelector('summary');
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      summary.focus();
    }
  });
  function closeOutside(event) {
    if (!menu.contains(event.target)) menu.open = false;
  }
  document.addEventListener('focusin', closeOutside);
  document.addEventListener('click', closeOutside);

  const intent = new AbortController();
  function start() {
    intent.abort();
    const script = document.createElement('script');
    script.src = film.href;
    document.head.append(script);
  }
  for (const type of ['wheel', 'touchstart', 'scroll']) {
    window.addEventListener(type, start, { passive: true, signal: intent.signal });
  }
  window.addEventListener('keydown', event => {
    if (['ArrowDown', 'PageDown', ' ', 'End'].includes(event.key)) start();
  }, { signal: intent.signal });
  if (window.scrollY || location.hash) start();
}
