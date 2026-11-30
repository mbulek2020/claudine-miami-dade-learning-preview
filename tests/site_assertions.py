"""Shared complete-page assertions for synthetic and eventual real inputs."""
from html.parser import HTMLParser
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import markdown

class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = set()
        self.links = []
        self.meta = {}
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, f'Duplicate ID: {attrs["id"]}'
            self.ids.add(attrs['id'])
        if tag in ('a', 'link') and 'href' in attrs:
            self.links.append(attrs['href'])
        if tag in ('img', 'script') and 'src' in attrs:
            self.links.append(attrs['src'])
        if tag == 'meta':
            self.meta[attrs.get('name')] = attrs.get('content')

def words(text):
    return re.findall(r'\w+|[^\w\s]', unescape(re.sub(r'<[^>]*>', '', text)))

def assert_site(build, articles, output):
    output = Path(output).resolve()
    pages = sorted(output.rglob('*.html'))
    assert len(pages) == 6, f'Expected six pages, got {len(pages)}'
    for a in articles:
        text = (output / a['slug'] / 'index.html').read_text()
        body = text.split('<div id="article-body" class="prose">')[1].split('</div><!-- article-body -->')[0]
        assert words(body) == words(markdown.markdown(a['body'], extensions=['tables'])), f'Body changed: {a["slug"]}'
        assert 'SECRET PRODUCTION' not in text
        assert '<details class="mobile-toc">' in text
        assert '<summary>On this page</summary>' in text
        assert 'class="toc-nav desktop-toc"' in text
        doc = Document(text)
        assert doc.meta['description'] == a['description']
        assert a['seo_title'] in unescape(re.search(r'<title>(.*?)</title>', text).group(1))
        for n, source in a['sources'].items():
            assert 'source-' + n in doc.ids
            assert source['url'] in doc.links
        for n in re.findall(r'\[(\d+)\]', a['body']):
            assert '#source-' + n in doc.links
            assert '#cite-' + n + '-1' in doc.links
    for page in pages:
        text = page.read_text()
        doc = Document(text)
        assert doc.meta['robots'] == 'noindex, nofollow'
        assert build.DATE_LABEL in text
        assert 'Public draft preview' in text
        assert 'name="viewport"' in text
        assert 'Miami-Dade Home Guide' in text
        for link in doc.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            assert not url.path.startswith('/'), f'Root-relative URL: {link}'
            target = (page.parent / unquote(url.path)).resolve() if url.path else page
            if target.is_dir():
                target /= 'index.html'
            assert target.is_relative_to(output), f'Escaping URL: {link}'
            assert target.exists(), f'Missing target: {page}: {link}'
            if url.fragment:
                assert url.fragment in Document(target.read_text()).ids, f'Missing fragment: {link}'
    home = (output / 'index.html').read_text()
    assert home.count('data-article ') == 5
    assert home.count('data-filter=') == 1 + len(set(a['topic'] for a in articles))
    assert 'data-search-tools hidden' in home
    assert '<noscript>' in home
    assert 'data-article hidden' not in home
    assert 'aria-live="polite"' in home
    assert (output / 'robots.txt').read_text() == 'User-agent: *\nDisallow: /\n'
    assert (output / '.nojekyll').exists()
    assert (output / 'assets' / 'favicon.svg').exists()
