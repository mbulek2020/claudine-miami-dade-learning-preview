/* Progressive enhancement: all articles remain readable without JavaScript. */
(() => {
  'use strict';
  const tools = document.querySelector('[data-search-tools]');
  if (!tools) return;
  const input = document.querySelector('#article-search');
  const clear = document.querySelector('#clear-search');
  const count = document.querySelector('#result-count');
  const empty = document.querySelector('#no-results');
  const cards = Array.from(document.querySelectorAll('[data-article]'));
  const pills = Array.from(document.querySelectorAll('[data-filter]'));
  let activeTopic = 'all';
  function update() {
    const terms = input.value.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
    let visible = 0;
    cards.forEach(card => {
      const haystack = card.dataset.search.toLocaleLowerCase();
      const match = (activeTopic === 'all' || card.dataset.topic === activeTopic)
        && terms.every(term => haystack.includes(term));
      card.hidden = !match;
      if (match) visible += 1;
    });
    pills.forEach(pill => pill.setAttribute('aria-pressed', String(pill.dataset.filter === activeTopic)));
    count.textContent = `${visible} ${visible === 1 ? 'guide' : 'guides'}`;
    empty.hidden = visible !== 0;
  }
  input.addEventListener('input', update);
  pills.forEach(pill => pill.addEventListener('click', () => {
    activeTopic = pill.dataset.filter;
    update();
  }));
  clear.addEventListener('click', () => {
    input.value = '';
    activeTopic = 'all';
    update();
    input.focus();
  });
  update();
  tools.hidden = false;
})();
