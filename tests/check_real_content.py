"""Validate the eventual five real drafts in scratch, without publishing docs/."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
from site_assertions import assert_site

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('preview_build', ROOT / 'build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--content', type=Path, default=ROOT / 'content')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='miami-real-check-', dir=os.environ.get('TMPDIR')) as tmp:
        root = Path(tmp)
        output = root / 'project-preview'
        articles = build.build(args.content, output)
        assert_site(build, articles, output)
        metadata = [{'topic': a['topic'], 'search': a['title'] + ' ' + a['summary'] + ' ' + a['topic']} for a in articles]
        fixture = root / 'search-fixture.json'
        fixture.write_text(json.dumps(metadata))
        subprocess.run(['node', str(ROOT / 'tests' / 'test_search.js'), str(fixture)], check=True)
        print('PASS: five real source bodies, six pages, metadata, citations, local links/fragments, noindex, TOC, favicon, search. No public docs written.')
