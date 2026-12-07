document.getElementById("copyright-year").textContent = new Date().getFullYear();

// Category filter for the Work list. The page works without this:
// with no JavaScript, every story shows and the filter bar stays hidden.

function setupFilters() {
  const bar = document.getElementById('filters');
  const work = document.getElementById('work');
  const dataEl = document.getElementById('categoriesData');
  if (!bar || !work || !dataEl) return;

  const categories = JSON.parse(dataEl.textContent);
  const clips = [...work.querySelectorAll('.clip')];
  const groups = [...work.querySelectorAll('.work-group')];
  const clipCats = (li) => (li.dataset.categories || '').split(' ').filter(Boolean);

  // Only offer categories that at least one story uses, in categories.json order
  const used = new Set(clips.flatMap(clipCats));
  const options = Object.entries(categories)
    .filter(([slug]) => used.has(slug))
    .map(([slug, label]) => ({ slug, label }));
  if (!options.length) return;

  const makeButton = (slug, label) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.dataset.slug = slug;
    b.textContent = label;
    b.setAttribute('aria-pressed', slug === 'all' ? 'true' : 'false');
    return b;
  };

  bar.append(makeButton('all', 'All'), ...options.map((c) => makeButton(c.slug, c.label)));
  bar.setAttribute('role', 'group');
  bar.setAttribute('aria-label', 'Filter stories by category');
  bar.hidden = false;

  bar.addEventListener('click', (e) => {
    const button = e.target.closest('button');
    if (!button) return;
    const slug = button.dataset.slug;
    for (const b of bar.querySelectorAll('button')) {
      b.setAttribute('aria-pressed', String(b === button));
    }
    for (const li of clips) {
      li.hidden = slug !== 'all' && !clipCats(li).includes(slug);
    }
    // Hide a section whose stories are all filtered out
    for (const group of groups) {
      group.hidden = !group.querySelector('.clip:not([hidden])');
    }
  });
}

setupFilters();
