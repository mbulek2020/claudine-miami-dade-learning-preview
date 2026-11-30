"""Synthetic fixtures only. Never build these into public docs/."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('preview_build', ROOT / 'build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

class ScopeTests(unittest.TestCase):
    def test_miami_dade_shell_and_single_config_date(self):
        self.assertTrue((ROOT / 'site_config.json').exists(), 'Miami-Dade config not implemented')
        config = build.CONFIG
        self.assertEqual(config['research_date'], '2026-11-30')
        self.assertEqual(config['guide_name'], 'Miami-Dade Home Guide')
        page = build.shell('Test', 'Synthetic test only', '<main id="main">Test</main>')
        self.assertIn('Miami-Dade Home Guide', page)
        self.assertIn('November 30, 2026', page)
        self.assertNotIn('Broward', page)
        self.assertNotIn('November 29', page)
        self.assertIn('noindex, nofollow', page)

import os
import tempfile


def synthetic_article(index, category=None):
    """Deliberately fictional fixture, not editorial content."""
    return f'''# Synthetic fixture {index}

## SEO production notes
- SEO title: Synthetic SEO {index}
- Proposed slug: /synthetic-topic-{index}/
- Meta description: Synthetic description {index}
- Short summary: Synthetic alpha beta summary {index}
- Category: {category or f'Arbitrary topic {index}'}

<!-- BODY START -->
## Fixture heading {index}

Synthetic claim {index}, retained verbatim. [1] Repeated citation. [1]

| Synthetic column | Value |
| --- | --- |
| Unchanged cell | 10 |

[Sibling](/synthetic-topic-{(index + 1) % 5}/)
<!-- BODY END -->

## Sources
[1] https://example.org/source-{index} — Synthetic source {index}

## Internal-link and image production notes
SECRET PRODUCTION NOTES NOT FOR READERS
'''


class ParserTests(unittest.TestCase):
    def test_five_arbitrary_categories_and_explicit_bodies(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            content = Path(tmp)
            for i in range(5):
                (content / f'{i}.md').write_text(synthetic_article(i))
            self.assertIn('content_dir', __import__('inspect').signature(build.load_articles).parameters,
                          'Parser needs explicit input directory for isolated fixtures')
            articles = build.load_articles(content)
            self.assertEqual(len(articles), 5)
            self.assertEqual([a['topic'] for a in articles], [f'Arbitrary topic {i}' for i in range(5)])
            for i, article in enumerate(articles):
                raw = synthetic_article(i)
                self.assertEqual(article['body'], raw.split('<!-- BODY START -->')[1].split('<!-- BODY END -->')[0].strip())
                self.assertEqual(article['sources']['1']['url'], f'https://example.org/source-{i}')
                self.assertNotIn('SECRET', article['body'])
            self.assertIn('Arbitrary topic 4', build.render_home(articles))
            self.assertNotIn('Broward', build.render_home(articles))
            self.assertIn('buyers, owners and sellers', build.render_home(articles))

    def test_reject_invalid_metadata_before_output(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            content = Path(tmp)
            for i in range(5):
                (content / f'{i}.md').write_text(synthetic_article(i))
            for bad in [synthetic_article(0).replace('- Category: Arbitrary topic 0\n', ''),
                        synthetic_article(0).replace('/synthetic-topic-0/', '../escape'),
                        synthetic_article(0).replace('<!-- BODY END -->', ''),
                        synthetic_article(0).replace('[1] https://example.org/source-0 — Synthetic source 0', '')]:
                (content / '0.md').write_text(bad)
                with self.assertRaises(ValueError):
                    build.load_articles(content)
            (content / '0.md').write_text(synthetic_article(0))
            (content / '4.md').unlink()
            with self.assertRaises(ValueError):
                build.load_articles(content)


import subprocess
import sys
import json
from site_assertions import assert_site

class SiteTests(unittest.TestCase):
    def test_complete_site_cli_subpath_links_text_native_toc_and_search(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            content = root / 'fixtures'
            content.mkdir()
            for i in range(5):
                (content / f'{i}.md').write_text(synthetic_article(i))
            output = root / 'project-subpath'
            result = subprocess.run([sys.executable, str(ROOT / 'build.py'), '--content', str(content), '--output', str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((output / 'index.html').exists(), 'CLI must build to explicit isolated output')
            articles = build.load_articles(content)
            assert_site(build, articles, output)
            metadata = [{'topic': a['topic'], 'search': a['title'] + ' ' + a['summary'] + ' ' + a['topic']} for a in articles]
            fixture = root / 'search-fixture.json'
            fixture.write_text(json.dumps(metadata))
            result = subprocess.run(['node', str(ROOT / 'tests' / 'test_search.js'), str(fixture)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            result = subprocess.run([sys.executable, str(ROOT / 'tests' / 'check_real_content.py'), '--content', str(content)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('No public docs written', result.stdout)
            # Exercise the generated pages over HTTP behind a repository-style prefix.
            from functools import partial
            from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
            from threading import Thread
            from urllib.request import urlopen
            class QuietHandler(SimpleHTTPRequestHandler):
                def log_message(self, *args):
                    pass
            server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(root)))
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f'http://127.0.0.1:{server.server_port}/project-subpath/'
                for relative in ['index.html', 'assets/favicon.svg', 'assets/site.js', 'synthetic-topic-0/index.html']:
                    with urlopen(base + relative) as response:
                        self.assertEqual(response.status, 200)
                        self.assertEqual(response.read(), (output / relative).read_bytes())
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
            self.assertNotIn('Broward', (output / 'index.html').read_text())
            self.assertIn('mobile-toc', (output / 'assets' / 'site.css').read_text())
            # A pre-existing build must survive invalid inputs; no partial publication.
            old = (output / 'index.html').read_bytes()
            (content / '0.md').write_text(synthetic_article(0).replace('- Category: Arbitrary topic 0\n', ''))
            result = subprocess.run([sys.executable, str(ROOT / 'build.py'), '--content', str(content), '--output', str(output)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((output / 'index.html').read_bytes(), old)

if __name__ == '__main__':
    unittest.main()
