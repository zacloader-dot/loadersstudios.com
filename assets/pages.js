// Static pages need navigation only. Never start the homepage film here.
const header = document.querySelector('.top');
const menu = header.querySelector('details');
const trigger = menu.querySelector('summary');
function updateHeader() {
  header.classList.toggle('solid', window.scrollY > 40);
}
updateHeader();
window.addEventListener('scroll', updateHeader, { passive: true });
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.open) {
    menu.open = false;
    trigger.focus();
  }
});
function dismissMenu(event) {
  if (!menu.contains(event.target) || event.target.closest('a')) menu.open = false;
}
document.addEventListener('click', dismissMenu);
document.addEventListener('focusin', event => {
  if (!menu.contains(event.target)) menu.open = false;
});
