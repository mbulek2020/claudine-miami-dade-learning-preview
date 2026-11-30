/* Exercise the actual enhancement in a minimal dependency-free DOM contract. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const script = path.join(__dirname, '../assets/site.js');
function element(dataset = {}) {
  return {dataset, hidden: false, value: '', textContent: '', attrs: {}, handlers: {},
    addEventListener(event, callback) {this.handlers[event] = callback;},
    setAttribute(key, value) {this.attrs[key] = value;},
    focus() {this.focused = true;},
    fire(event) {this.handlers[event]({target: this});}};
}
const metadata = JSON.parse(fs.readFileSync(process.argv[2]));
assert.equal(metadata.length, 5);
const cards = metadata.map(a => element({topic: a.topic, search: a.search}));
const pills = ['all', ...new Set(metadata.map(a => a.topic))].map(topic => element({filter: topic}));
const input = element();
const tools = element(); tools.hidden = true;
const clear = element(); const count = element(); const empty = element();
const document = {
  querySelector(selector) {return {'[data-search-tools]': tools, '#article-search': input, '#clear-search': clear, '#result-count': count, '#no-results': empty}[selector] || null;},
  querySelectorAll(selector) {return {'[data-article]': cards, '[data-filter]': pills}[selector] || [];}
};
vm.runInNewContext(fs.readFileSync(script, 'utf8'), {document});
function check(query = '', topic = 'all') {
  const terms = query.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
  const expected = metadata.map(a => (topic === 'all' || a.topic === topic) && terms.every(t => a.search.toLocaleLowerCase().includes(t)));
  assert.deepEqual(cards.map(c => !c.hidden), expected);
  const number = expected.filter(Boolean).length;
  assert.equal(count.textContent, `${number} ${number === 1 ? 'guide' : 'guides'}`);
  assert.equal(empty.hidden, number !== 0);
}
assert.equal(tools.hidden, false);
check();
pills.slice(1).forEach(pill => {
  clear.fire('click'); pill.fire('click'); check('', pill.dataset.filter);
  assert.equal(pill.attrs['aria-pressed'], 'true');
});
clear.fire('click');
input.value = metadata[0].search.toUpperCase(); input.fire('input'); check(input.value);
pills[1].fire('click'); check(input.value, pills[1].dataset.filter);
input.value = 'zzzz-no-matching-guide-89273'; input.fire('input'); check(input.value, pills[1].dataset.filter);
assert.equal(cards.filter(c => !c.hidden).length, 0);
clear.fire('click'); check();
assert.equal(input.value, ''); assert.equal(input.focused, true);
assert.equal(pills[0].attrs['aria-pressed'], 'true');
input.value = metadata[3].search.split(' ').filter(Boolean).reverse().join(' '); input.fire('input'); check(input.value);
// Explicit singular status contract, independent of the real editorial wording.
const singularCards = [element({topic: 'One', search: 'unique'})];
const singularDoc = {...document, querySelectorAll: s => s === '[data-article]' ? singularCards : pills};
input.value = ''; vm.runInNewContext(fs.readFileSync(script, 'utf8'), {document: singularDoc});
assert.equal(count.textContent, '1 guide');
vm.runInNewContext(fs.readFileSync(script, 'utf8'), {document: {querySelector: () => null}});
console.log('PASS: real search script, all categories, multiword/case search, combined filters, counts, empty state, clear/focus, article no-op');
