// Keep anchor navigation native while giving keyboard activation a visible press.
for (const link of document.querySelectorAll('nav a, .button, .card')) {
  link.addEventListener('keydown', event => {
    if (event.key === 'Enter') link.classList.add('pressed');
  });
  for (const type of ['keyup', 'blur']) {
    link.addEventListener(type, () => link.classList.remove('pressed'));
  }
}
function moveToSection(event) {
  const link = event.target.closest('a[href^="#"]');
  if (!link || event.defaultPrevented || event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
  const section = document.querySelector(link.hash);
  if (!section) return;
  event.preventDefault();
  const start = scrollY;
  const end = Math.min(Math.max(0, document.documentElement.scrollHeight - innerHeight),
    Math.max(0, section.getBoundingClientRect().top + start - 24));
  if (location.hash !== link.hash) history.pushState(null, '', link.hash);
  section.tabIndex = -1;
  section.focus({preventScroll: true});
  cancelAnimationFrame(frame);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    scrollTo(0, end);
    return;
  }
  const time = performance.now();
  function step(now) {
    const t = Math.min(1, (now - time) / 360);
    scrollTo(0, start + (end - start) * (1 - (1 - t) ** 3));
    if (t < 1) frame = requestAnimationFrame(step);
  }
  frame = requestAnimationFrame(step);
}
let frame = 0;
document.addEventListener('click', moveToSection);

// Subtle cursor tracking, available only with a precise pointer.
if (matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)').matches) {
  for (const button of document.querySelectorAll('.button, nav a')) {
    button.addEventListener('pointermove', event => {
      const rect = button.getBoundingClientRect();
      button.style.setProperty('--cursor-x', event.clientX - rect.left + 'px');
      button.style.setProperty('--cursor-y', event.clientY - rect.top + 'px');
    });
  }
}

