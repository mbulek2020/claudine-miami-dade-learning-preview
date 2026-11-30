"""Build a static, repo-subpath-safe public draft preview (Python Markdown required)."""
from pathlib import Path
import re
import html
import shutil
import markdown
import json
from datetime import date

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
CONFIG = json.loads((ROOT / 'site_config.json').read_text(encoding='utf-8'))
RESEARCH_DATE = date.fromisoformat(CONFIG['research_date'])
DATE_LABEL = f'{RESEARCH_DATE:%B} {RESEARCH_DATE.day}, {RESEARCH_DATE.year}'
def load_articles(content_dir=None):
    content_dir = Path(content_dir) if content_dir is not None else ROOT / 'content'
    paths = sorted(content_dir.glob('*.md'))
    if len(paths) != 5:
        raise ValueError('Expected exactly five reviewed draft inputs; content is not ready')
    articles = []
    slugs = set()
    for index, path in enumerate(paths):
        raw = path.read_text(encoding='utf-8')
        def field(name):
            match = re.search(r'^- ' + re.escape(name) + r': (.+)$', raw, re.M)
            if not match or not match.group(1).strip():
                raise ValueError(f'{path.name}: missing {name}')
            return match.group(1).strip()
        if raw.count('<!-- BODY START -->') != 1 or raw.count('<!-- BODY END -->') != 1:
            raise ValueError(f'{path.name}: expected one explicit BODY START/END marker pair')
        before, remainder = raw.split('<!-- BODY START -->')
        if '<!-- BODY END -->' not in remainder:
            raise ValueError(f'{path.name}: body markers out of order')
        body = remainder.split('<!-- BODY END -->')[0].strip()
        title = re.match(r'^# (.+)', raw)
        slug = field('Proposed slug').strip('/')
        if not title or not body or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in slugs or slug == 'assets':
            raise ValueError(f'{path.name}: invalid title/body or unsafe/duplicate slug')
        slugs.add(slug)
        sources = {}
        for n, url, label in re.findall(r'^\[(\d+)\] (https?://\S+) — (.+)$', raw, re.M):
            if n in sources:
                raise ValueError(f'{path.name}: duplicate source {n}')
            sources[n] = {'url': url, 'label': label}
        if not set(re.findall(r'\[(\d+)\]', body)) <= set(sources):
            raise ValueError(f'{path.name}: unresolved numeric citation')
        articles.append(dict(filename=path.name, title=title.group(1), seo_title=field('SEO title'),
                             slug=slug, description=field('Meta description'), summary=field('Short summary'),
                             body=body, sources=sources, topic=field('Category'), index=index))
    return articles


def esc(value):
    return html.escape(str(value), quote=True)


def shell(title, description, body, prefix=''):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#163b55">
<title>{esc(title)} | Claudine Bulek</title>
<link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
<link rel="stylesheet" href="{prefix}assets/site.css">
<script src="{prefix}assets/site.js" defer></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="draft-banner"><strong>Public draft preview</strong><span>For review · Research checked {DATE_LABEL}</span></div>
<header class="site-header"><div class="nav-wrap">
<a class="brand" href="{prefix}index.html" aria-label="Claudine Bulek — {esc(CONFIG['guide_name'])}"><span class="brand-mark" aria-hidden="true">CB</span><span><strong>Claudine Bulek</strong><small>{esc(CONFIG['guide_name'].upper())}</small></span></a>
<nav aria-label="Main navigation"><a href="{prefix}index.html#library">Learning library</a><a class="homepage-link" href="https://claudinebulek.com/">Claudine’s homepage <span aria-hidden="true">↗</span></a></nav>
</div></header>
{body}
<footer class="site-footer"><div class="footer-grid"><a class="footer-brand" href="{prefix}index.html">Claudine Bulek<span>{esc(CONFIG['guide_name'])}</span></a><p>Educational drafts for human review.<br>Not individualized legal, tax, insurance or lending advice.</p><a href="https://claudinebulek.com/">Visit Claudine’s homepage ↗</a></div><div class="footer-note">Public preview · Research checked {DATE_LABEL} · Not for publication</div></footer>
</body></html>'''


def artwork(a, prefix=''):
    return f'<img src="{prefix}assets/cover-{a["index"]}.svg" alt="Editorial illustration: {esc(a["topic"].lower())}" width="800" height="520" loading="lazy">'


def card(a, prefix='', featured=False):
    return f'''<article class="story-card {'featured' if featured else ''}" data-article data-topic="{esc(a['topic'])}" data-search="{esc(a['title'] + ' ' + a['summary'] + ' ' + a['topic'])}">
<a class="card-art" href="{prefix}{a['slug']}/index.html" tabindex="-1" aria-hidden="true">{artwork(a, prefix)}</a>
<div class="card-copy"><p class="eyebrow">{'START HERE · ' if featured else ''}{esc(a['topic'])}</p><h3><a href="{prefix}{a['slug']}/index.html">{esc(a['title'])}</a></h3><p class="card-summary">{esc(a['summary'])}</p><a class="read-link" href="{prefix}{a['slug']}/index.html" aria-label="Read guide: {esc(a['title'])}">Read guide <span aria-hidden="true">→</span></a></div></article>'''


def render_home(articles):
    filters = ''.join(f'<button type="button" class="topic-pill" data-filter="{esc(t)}" aria-pressed="false">{esc(t)}</button>' for t in dict.fromkeys(a['topic'] for a in articles))
    body = f'''<main id="main">
<section class="hero"><div class="hero-inner"><div class="hero-copy"><p class="eyebrow">THE {esc(CONFIG['guide_name'].upper())}</p><h1>A little clarity.<br>A more confident<br><em>next chapter.</em></h1><p>Local guides for Miami-Dade buyers, owners and sellers — practical context for the questions behind your next move.</p><a class="hero-link" href="#library">Find your starting point <span aria-hidden="true">↓</span></a></div><figure class="hero-art"><img src="assets/home.svg" width="720" height="570" alt="Illustration of a home, a palm and an open path"><figcaption>Original editorial illustrations</figcaption></figure></div></section>
<section class="library wrap" id="library" aria-labelledby="library-heading"><div class="section-head"><div><p class="eyebrow">LEARNING LIBRARY</p><h2 id="library-heading">Good questions. Clearer next steps.</h2></div><p class="library-count">Five guides. One place to start.</p></div>
<div class="library-tools" data-search-tools hidden><label class="search-label" for="article-search">Find a guide</label><div class="search-row"><input type="search" id="article-search" placeholder="Search guides, questions, topics…" autocomplete="off"><button type="button" id="clear-search">Clear</button></div><div class="topic-filters" role="group" aria-label="Filter articles by topic"><button type="button" class="topic-pill" data-filter="all" aria-pressed="true">All guides</button>{filters}</div><p id="result-count" class="result-count" role="status" aria-live="polite">5 guides</p></div>
<div class="story-grid">{''.join(card(a, featured=i == 0) for i, a in enumerate(articles))}</div><p id="no-results" class="no-results" hidden>No guides match your search. Try another word or choose All guides.</p>
<noscript><p class="no-script">All five guides are shown. Search and topic filters are available when JavaScript is enabled.</p></noscript></section>
<section class="next-step wrap"><div><p class="eyebrow">YOUR NEXT CONVERSATION</p><h2>Bring your questions.<br>Start with Claudine.</h2></div><a class="button" href="https://claudinebulek.com/">Visit Claudine’s homepage <span aria-hidden="true">↗</span></a></section></main>'''
    return shell(CONFIG['guide_name'], 'Explore educational draft guides for Miami-Dade buyers, owners and sellers.', body)


def render_article(a, articles):
    md = markdown.Markdown(extensions=['tables', 'toc'])
    body_html = md.convert(a['body'])
    counts = {}
    def cite(match):
        n = match.group(1)
        if n not in a['sources']:
            raise ValueError(f'Unresolved citation {n}: {a["slug"]}')
        counts[n] = counts.get(n, 0) + 1
        return f'<sup class="citation"><a id="cite-{n}-{counts[n]}" href="#source-{n}" aria-label="Source {n}">[{n}]</a></sup>'
    body_html = re.sub(r'\[(\d+)\]', cite, body_html)
    for sibling in articles:
        body_html = body_html.replace(f'href="/{sibling["slug"]}/"', f'href="../{sibling["slug"]}/index.html"')
    bibliography = ''
    for n, source in a['sources'].items():
        backlink = f'<a class="source-back" href="#cite-{n}-1" aria-label="Return to first citation of source {n}">↑ Return to text</a>' if n in counts else ''
        bibliography += f'<li id="source-{n}"><span class="source-number">[{n}]</span><a href="{esc(source["url"])}">{esc(html.unescape(source["label"]))}</a>{backlink}</li>'
    related = [x for x in articles if x['slug'] != a['slug']][:3]
    body = f'''<main id="main"><div class="article-top wrap"><a class="back-link" href="../index.html#library">← Back to the learning library</a><p class="eyebrow">{esc(a['topic'])}</p><h1>{esc(a['title'])}</h1><p class="article-deck">{esc(a['summary'])}</p><div class="article-byline"><span>Claudine Bulek · {esc(CONFIG['guide_name'])}</span><span>Research checked <time datetime="{CONFIG['research_date']}">{DATE_LABEL}</time></span></div></div>
<div class="article-layout wrap"><aside class="article-aside"><nav class="toc-nav desktop-toc" aria-label="On this page"><p class="eyebrow">ON THIS PAGE</p>{md.toc}<a class="toc-sources" href="#sources">Sources & references</a></nav><details class="mobile-toc"><summary>On this page</summary><nav class="toc-nav" aria-label="Article contents">{md.toc}<a class="toc-sources" href="#sources">Sources & references</a></nav></details></aside><div class="article-main"><figure class="article-cover">{artwork(a, '../')}<figcaption>Original illustration · Not a property photograph or official document</figcaption></figure><div id="article-body" class="prose">{body_html}</div><!-- article-body -->
<section id="sources" class="sources" aria-labelledby="sources-heading"><p class="eyebrow">RESEARCH & REFERENCE</p><h2 id="sources-heading">Sources</h2><p>Source numbers correspond to the references in this draft. Research checked {DATE_LABEL}; changing guidance needs review before publication.</p><ol>{bibliography}</ol></section><a class="back-link bottom-back" href="../index.html#library">← Back to all guides</a></div></div>
<section class="related wrap" aria-labelledby="related-heading"><div class="section-head"><div><p class="eyebrow">KEEP READING</p><h2 id="related-heading">Build the rest of your picture.</h2></div></div><div class="related-grid">{''.join(card(x, '../') for x in related)}</div></section></main>'''
    return shell(a['seo_title'], a['description'], body, '../')


def build(content_dir=None, output_dir=None):
    articles = load_articles(content_dir)
    # Render/validate every article before touching output.
    pages = {'index.html': render_home(articles)}
    pages.update({a['slug'] + '/index.html': render_article(a, articles) for a in articles})
    output = Path(output_dir) if output_dir is not None else OUT
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / 'assets', output / 'assets', dirs_exist_ok=True)
    for relative, text in pages.items():
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8')
    (output / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', encoding='utf-8')
    (output / '.nojekyll').write_text('', encoding='utf-8')
    print(f'Built {len(pages)} HTML pages in {output} (5 complete draft articles).')
    return articles


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--content', type=Path, default=ROOT / 'content', help='Directory containing exactly five reviewed Markdown articles')
    parser.add_argument('--output', type=Path, default=OUT, help='Generated site directory (default: docs)')
    args = parser.parse_args()
    try:
        build(args.content, args.output)
    except ValueError as error:
        parser.exit(2, f'Content validation failed: {error}\n')
