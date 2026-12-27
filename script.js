(() => {
  const root = document.documentElement, theme = document.querySelector('.theme');
  const updateTheme = () => { if (!theme) return; const dark = root.dataset.theme === 'dark'; theme.textContent = ''; theme.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode'); };
  updateTheme();
  theme?.addEventListener('click', () => { root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'; try { localStorage.setItem('dht-theme', root.dataset.theme); } catch {} updateTheme(); });
  const toggle = document.querySelector('.nav-toggle'), nav = document.querySelector('#nav');
  const closeNav = () => { nav?.classList.remove('open'); toggle?.setAttribute('aria-expanded', 'false'); };
  toggle?.addEventListener('click', () => { const opened = nav.classList.toggle('open'); toggle.setAttribute('aria-expanded', String(opened)); });
  nav?.querySelectorAll('a').forEach(a => a.addEventListener('click', closeNav));
  document.addEventListener('keydown', e => { if(e.key === 'Escape') closeNav(); });
  const filters = [...document.querySelectorAll('.filter')], papers = [...document.querySelectorAll('.publication')], search = document.querySelector('#pub-search'), count = document.querySelector('#pub-count');
  if (papers.length && search && count) {
    let current = 'selected';
    function render() {
      const term = search.value.toLowerCase().trim();
      let n = 0;
      papers.forEach(p => { const review = p.dataset.review === 'true'; const matchesType = current === 'all' || (current === 'under-review' ? review : !review && (current === 'selected' ? (term || p.dataset.selected === 'true') : p.dataset.kind === current)); const matchesTerm = !term || p.textContent.toLowerCase().includes(term); p.hidden = !(matchesType && matchesTerm); if (!p.hidden) n++; });
      count.textContent = n ? `Showing ${n} of ${papers.length} publications` : 'No matching publications. Try a different keyword or filter.';
    }
    filters.forEach(b => b.addEventListener('click', () => { current = b.dataset.filter; filters.forEach(x => { x.classList.toggle('active', x === b); x.setAttribute('aria-pressed', String(x === b)); }); render(); }));
    search.addEventListener('input', render); render();
  }
  document.querySelectorAll('[data-print]').forEach(x => x.addEventListener('click', () => window.print()));
})();
