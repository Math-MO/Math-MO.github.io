#!/usr/bin/env python3
"""Checks the generated pages without opening them: `python3 tools/check_site.py`.

Every internal link, image and stylesheet must exist, every page must have its twin in the other languages,
one <h1>, a description, a canonical address, valid JSON-LD, and an `alt` on every image.
"""
import json
import os
import posixpath
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from build import BASE, SITE  # noqa: E402


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.h1, self.problems = [], set(), 0, []
        self.description = self.canonical = None
        self.alternates, self.ld, self.in_ld = {}, [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        if tag == 'h1':
            self.h1 += 1
        if tag == 'img':
            if 'alt' not in a:
                self.problems.append('image without alt: %s' % a.get('src'))
            if 'width' not in a or 'height' not in a:
                self.problems.append('image without size: %s' % a.get('src'))
        if tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'link' and a.get('rel') == 'alternate':
            self.alternates[a.get('hreflang')] = a.get('href')
        if tag == 'script':
            self.in_ld = a.get('type') == 'application/ld+json'
            if 'src' in a:
                self.problems.append('script file: %s' % a['src'])
        for name in ('href', 'src'):
            if name in a and not (tag == 'link' and a.get('rel') in ('canonical', 'alternate')):
                self.links.append(a[name])
        for source in a.get('srcset', '').split(','):
            if source.strip():
                self.links.append(source.split()[0])

    def handle_data(self, data):
        if self.in_ld:
            self.ld.append(data)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_ld = False


def main():
    pages = []
    for folder, folders, files in os.walk(ROOT):
        folders[:] = [f for f in folders if not f.startswith('.') and f not in ('tools', '__pycache__')]
        pages += [os.path.relpath(os.path.join(folder, f), ROOT) for f in files if f.endswith('.html')]
    readers, problems = {}, []
    for page in sorted(pages):
        reader = Reader()
        reader.feed(open(os.path.join(ROOT, page), encoding='utf-8').read())
        readers[page] = reader
    for page, reader in readers.items():
        say = lambda text: problems.append('%s: %s' % (page, text))  # noqa: E731
        for text in reader.problems:
            say(text)
        if reader.h1 != 1:
            say('%d <h1>' % reader.h1)
        if not reader.description:
            say('no description')
        for raw in reader.ld:
            try:
                json.loads(raw)
            except ValueError as error:
                say('bad JSON-LD: %s' % error)
        for link in reader.links:
            parts = urlsplit(link)
            if parts.scheme in ('mailto', 'https'):
                continue
            if parts.scheme or parts.netloc:
                say('unexpected link: %s' % link)
                continue
            if link.startswith('/'):
                target = unquote(parts.path).lstrip('/')
            else:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(page), unquote(parts.path)))
            target = '' if target == '.' else target
            if target.startswith('..'):
                say('link out of the site: %s' % link)
                continue
            if parts.path.endswith('/') or target == '' or os.path.isdir(os.path.join(ROOT, target)):
                target = posixpath.join(target, 'index.html')
            if not os.path.isfile(os.path.join(ROOT, target)):
                say('broken link: %s' % link)
            elif parts.fragment and target in readers and parts.fragment not in readers[target].ids:
                say('missing anchor: %s' % link)
        if page == '404.html':
            continue
        if reader.canonical != BASE + (page[:-len('index.html')]):
            say('canonical is %s' % reader.canonical)
        for lang in SITE['languages']:
            twin = reader.alternates.get(lang, '')
            if not twin.startswith(BASE) or not os.path.isfile(os.path.join(ROOT, twin[len(BASE):], 'index.html')):
                say('no %s twin (%s)' % (lang, twin))
        if 'x-default' not in reader.alternates:
            say('no x-default')
    for name in ('app-ads.txt', 'robots.txt', 'sitemap.xml', 'favicon.ico', 'apple-touch-icon.png',
                 'site.webmanifest', '.nojekyll', '404.html', 'assets/fonts/OFL-Baloo2.txt'):
        if not os.path.isfile(os.path.join(ROOT, name)):
            problems.append('missing file: %s' % name)
    print('%d pages checked' % len(pages))
    for line in problems:
        print('  ' + line)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
