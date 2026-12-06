// Loaders Studios v2: header, the scroll film, the sideways door shelf and gentle reveals.
// Every part checks it is on the page first, so one script serves every page.
{
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.classList.remove('no-js');

// close the phone menu when a link in it is tapped
document.querySelectorAll('details.menu a').forEach(a => a.addEventListener('click', () => a.closest('details').removeAttribute('open')));

const top = document.querySelector('.top');
// the site root, worked out from this script's own address, so the film also loads in a preview copy
const ROOT = document.currentScript.src.replace(/assets\/v2\.js.*$/, '');

// ---------- the film ----------
// 9 stills, one per beat. Between each pair, a clip cut into 48 frames plays as you scroll,
// blending between neighbouring frames. Frames load one gap at a time, nearest first.
const story = document.getElementById('story');
const cv = document.getElementById('cv');
let drawFilm = () => {};
if (story && cv) {
  const ctx = cv.getContext('2d');
  const STILLS = 9, FR = 48, GAPS = ['12', '23', '34', '45', '56', '67', '78', '89'];
  const img = src => { const i = new Image(); i.decoding = 'async'; i.src = src; return i; };
  const stills = [], clips = {};
  for (let k = 1; k <= STILLS; k++) stills.push(img(`${ROOT}film/s${k}.webp`));
  const ensure = g => {
    if (g < 0 || g >= GAPS.length || clips[g]) return;
    clips[g] = [];
    for (let i = 1; i <= FR; i++) clips[g].push(img(`${ROOT}film/c${GAPS[g]}/f${String(i).padStart(3, '0')}.webp`));
  };
  let W = 0, H = 0, DPR = 1, lastKey = '';
  const size = () => { DPR = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * DPR; cv.height = H * DPR; lastKey = ''; };
  const ro = new ResizeObserver(size); ro.observe(cv); size();
  const ok = i => i && i.complete && i.naturalWidth > 0;
  const cover = (im, alpha) => {
    const s = Math.max(W / im.naturalWidth, H / im.naturalHeight);
    const w = im.naturalWidth * s, h = im.naturalHeight * s, fx = W < 700 ? 0.42 : 0.5;
    ctx.globalAlpha = alpha; ctx.drawImage(im, (W - w) * fx, (H - h) / 2, w, h); ctx.globalAlpha = 1;
  };
  drawFilm = () => {
    const r = story.getBoundingClientRect();
    const prog = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
    const b = prog * (STILLS - 1);
    const k = Math.min(STILLS - 2, Math.floor(b)), fr = b - k;
    let A, B = null, mix = 0;
    if (reduce) A = stills[fr < .5 ? k : k + 1];
    else {
      ensure(k); ensure(fr > .5 ? k + 1 : k - 1);
      const t = Math.min(1, Math.max(0, (fr - 0.1) / 0.8)) * (FR - 1);
      const i = Math.floor(t), arr = clips[k]; mix = t - i;
      A = ok(arr[i]) ? arr[i] : (t < FR / 2 ? stills[k] : stills[k + 1]);
      if (mix > 0.02 && ok(arr[i + 1])) B = arr[i + 1];
    }
    if (!ok(A)) return;
    const key = A.src + (B ? B.src + mix.toFixed(2) : '') + W + H;
    if (key === lastKey) return; lastKey = key;
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    cover(A, 1); if (B) cover(B, mix);
  };
}

// ---------- doors slide sideways while the shelf is pinned ----------
const shelf = document.querySelector('.shelf');
const track = document.getElementById('track');
const slide = () => {
  if (!shelf || !track || innerWidth <= 700) { if (track) track.style.transform = ''; return; }
  const r = shelf.getBoundingClientRect();
  const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
  const max = Math.max(0, track.scrollWidth - innerWidth + 32);
  track.style.transform = `translateX(${-p * max}px)`;
};

function frame() {
  if (top && !top.classList.contains('always')) top.classList.toggle('solid', scrollY > 40);
  drawFilm();
  slide();
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

// ---------- reveal blocks as they arrive ----------
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .2 });
document.querySelectorAll('.rv').forEach(el => reduce ? el.classList.add('in') : io.observe(el));
}
