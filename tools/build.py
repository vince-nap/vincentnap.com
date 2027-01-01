#!/usr/bin/env python3
"""Builds the pages of vincentnap.com from content/. Standard library only.

    python3 tools/build.py

content/stream/2027-01-31-0914.en.txt
    One entry, exactly as it was pasted. The file name says when (Amsterdam time) and in
    which language. A blank line starts a new paragraph; a line break stays a line break.
    Only *italic*, **bold**, [links](https://...), bare URLs, "> " quotes, a "# title" and a
    lone "---" mean something. Straight quotes are shown curly. The rest appears as written.

content/scraps.toml
    Passages cut from the stream, per category. Each must be in its entry word for word,
    once, within one paragraph; otherwise the build stops, so nothing is ever misquoted.

        [[category]]
        name = "doubt"              # as it reads in "Scraps on doubt and money"
        slug = "doubt"
        [[category.scrap]]
        from = "2027-01-31-0914"
        text = '''the passage, word for word'''
"""
import argparse
import hashlib
import html
import math
import re
import sys
import tomllib
from collections import defaultdict
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path
from types import SimpleNamespace as Thing
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
URL = 'https://www.vincentnap.com'  # vincentnap.com redirects here
AMSTERDAM = ZoneInfo('Europe/Amsterdam')
NOW = datetime.now(timezone.utc)
DRY_AFTER = 60  # days until the ink is black; the same number is in site/ink.js


def stop(message):
    sys.exit(f'build stopped: {message}')


# ---------------------------------------------------------------- reading

def blocks_of(text):
    """The paragraphs of an entry as (kind, text), with the marker that gives the kind removed."""
    for block in re.split(r'\n(?:[ \t]*\n)+', text):
        lines = block.split('\n')
        if all(line.startswith('>') for line in lines):
            yield 'quote', '\n'.join(re.sub(r'^> ?', '', line) for line in lines)
        elif re.fullmatch(r'(-{3,}|\*{3,}|\* \* \*)', block.strip()):
            yield 'break', ''
        elif block.startswith('# ') and len(lines) == 1:
            yield 'title', block[2:].strip()
        else:
            yield 'text', block


def read_stream(folder):
    entries = []
    for path in folder.glob('*.txt'):
        name = re.fullmatch(r'(\d{4}-\d\d-\d\d-\d{4})\.([a-z]{2})\.txt', path.name)
        if not name:
            stop(f'{path.name} should be named like 2027-01-31-0914.en.txt')
        text = path.read_text('utf-8-sig').strip('\n')
        if not text.strip():
            stop(f'{path.name} is empty')
        entries.append(Thing(
            id=name[1], lang=name[2], words=len(text.split()), lifts=[],
            at=datetime.strptime(name[1], '%Y-%m-%d-%H%M').replace(tzinfo=AMSTERDAM),
            blocks=list(blocks_of(text))))
    if len({e.id for e in entries}) != len(entries):
        stop('two entries have the same time')
    return sorted(entries, key=lambda e: e.at, reverse=True)


def read_scraps(path, entries):
    """The categories, with every scrap tied to its exact place in the stream."""
    if not path.exists():
        return []
    entry_of = {e.id: e for e in entries}
    categories = []
    for raw in tomllib.loads(path.read_text('utf-8')).get('category', []):
        category = Thing(name=raw['name'], slug=raw['slug'], scraps=[])
        for scrap in raw['scrap']:
            entry = entry_of.get(scrap['from']) or stop(f'no entry {scrap["from"]}')
            category.scraps.append(lift(entry, scrap['text'].strip('\n'), category))
        category.scraps.sort(key=lambda s: (-s.entry.at.timestamp(), s.block, s.start))
        categories.append(category)
    for entry in entries:
        entry.lifts.sort(key=lambda s: (s.block, s.start))
        for a, b in zip(entry.lifts, entry.lifts[1:]):
            if a.block == b.block and a.end > b.start:
                stop(f'two scraps overlap in {entry.id}: "{a.text[:40]}" and "{b.text[:40]}"')
    return categories


def lift(entry, text, category):
    found = [(n, i) for n, (_, block) in enumerate(entry.blocks)
             for i in range(len(block)) if block.startswith(text, i)]
    if len(found) != 1:
        stop(f'scrap is in {entry.id} {len(found)} times, should be once: "{text[:60]}"')
    if text.count('*') % 2:
        stop(f'scrap cuts through *emphasis*: "{text[:60]}"')
    (block, start), = found
    for known in entry.lifts:  # the same passage may be in more than one category
        if (known.block, known.start, known.text) == (block, start, text):
            known.categories.append(category)
            return known
    new = Thing(id=f'{entry.id}-{block}-{start}', entry=entry, text=text, block=block,
                start=start, end=start + len(text), categories=[category])
    entry.lifts.append(new)
    return new


# ---------------------------------------------------------------- text to HTML

ELISION = re.compile(r"(s|t|n|k|m|r|ns|tis|twas|em|til|cause|\d\ds?)\b", re.I)  # 's avonds, 't is, '90s


def curly(text):
    """Typographic quotes, one character for one, so positions in the text stay the same."""
    out = list(text)
    for i, ch in enumerate(text):
        if ch in '"\'':
            before = ''.join(out[:i]).rstrip('*_')[-1:]
            opens = not before or before.isspace() or before in '([{/-–—“‘'
            if ch == '"':
                out[i] = '“' if opens else '”'
            else:
                out[i] = '‘' if opens and not ELISION.match(text, i + 1) else '’'
    return ''.join(out)


LINK = re.compile(r'\[([^\]\n]+)\]\((https?://[^\s)]+)\)|(https?://[^\s<>“”]*[^\s<>“”.,;:!?)\]’])')
EMPHASIS = re.compile(r'\*\*(?=\S)(.+?)(?<=\S)\*\*'
                      r'|(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])'
                      r'|(?<!\w)_(?=\S)(.+?)(?<=\S)_(?!\w)', re.S)


def emphasis(text):
    def mark(m):
        return f'<strong>{m[1]}</strong>' if m[1] else f'<em>{m[2] or m[3]}</em>'
    return EMPHASIS.sub(mark, html.escape(text, quote=False)).replace('\n', '<br>\n')


def inline(text, links=True):
    out, at = [], 0
    for m in LINK.finditer(text):
        label = emphasis(m[1]) if m[1] else html.escape(re.sub(r'^https?://(www\.)?|/$', '', m[3]))
        out += [emphasis(text[at:m.start()]),
                f'<a href="{html.escape(m[2] or m[3])}" rel="noopener">{label}</a>' if links else label]
        at = m.end()
    return ''.join(out) + emphasis(text[at:])


def block_html(entry, n, lifted=True):
    """One paragraph; in the stream its lifted passages are marked and lead to their category."""
    kind, text = entry.blocks[n]
    if kind == 'break':
        return '<hr>'
    text, out, at = curly(text), [], 0
    for s in (s for s in entry.lifts if lifted and s.block == n):
        names = ', '.join(html.escape(c.name) for c in s.categories)
        out += [inline(text[at:s.start]),
                f'<a class="lift" id="{s.id}" href="/scraps/#{s.categories[0].slug}" data-on="{names}">'
                f'{inline(text[s.start:s.end], links=False)}</a>']
        at = s.end
    body = ''.join(out) + inline(text[at:])
    return {'text': f'<p>{body}</p>', 'title': f'<h2>{body}</h2>',
            'quote': f'<blockquote><p>{body}</p></blockquote>'}[kind]


# ---------------------------------------------------------------- pages

def day(at):
    return f'{at.day} {at:%B %Y}'


def dry(at):
    """How dry the ink is at the time of building, from 0 (fresh) to 10."""
    days = max(0, (NOW - at).total_seconds() / 86400)
    return round(10 * min(1, math.log1p(days) / math.log1p(DRY_AFTER)))


def ink(at):
    """The same for the page, with the time of writing, from which ink.js keeps it up to date."""
    return f'data-at="{at.isoformat(timespec="minutes")}" data-dry="{dry(at)}"'


def silence(newer, older):
    """White space between two entries, in lines: 1 within the hour, 3 a day, 6 a week, 8 a month."""
    hours = (newer.at - older.at).total_seconds() / 3600
    return min(12, round(1 + math.log2(1 + hours / 6)))


def sentence(links):
    return links[0] if len(links) == 1 else f'{", ".join(links[:-1])} and {links[-1]}'


def asset(out, name):
    """The address of a file with a fingerprint of its contents, so a change is never stale."""
    return f'/{name}?v={hashlib.sha256((out / name).read_bytes()).hexdigest()[:10]}'


def page(out, *, path, title, kind, nav, main):
    about = 'Vincent Nap, a stream of consciousness.'
    return f'''<!doctype html>
<html lang="en" class="{kind}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; font-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{about}">
<link rel="canonical" href="{URL}{path}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{about}">
<meta property="og:image" content="{URL}{asset(out, 'card.png')}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{asset(out, 'favicon.svg')}" type="image/svg+xml">
<link rel="alternate" href="/feed.xml" type="application/atom+xml" title="Vincent Nap">
<link rel="preload" href="/fonts/gentium-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset(out, 'style.css')}">
<script src="{asset(out, 'ink.js')}"></script>
</head>
<body>
<header class="row">
<h1><a href="/">Vincent Nap</a></h1>
{nav}
</header>
<main>
{main}
</main>
</body>
</html>
'''


def stream_page(out, entries, categories):
    nav = ''
    if categories:
        links = [f'<a href="/scraps/#{c.slug}">{html.escape(c.name)}</a>' for c in categories]
        nav = f'<nav aria-label="Scraps"><a href="/scraps/">Scraps</a> on {sentence(links)}</nav>'
    rows = []
    for newer, e in zip([None, *entries], entries):
        gap = f' data-gap="{silence(newer, e)}"' if newer else ''
        when = f'{e.at:%H:%M}'
        if not newer or newer.at.date() != e.at.date():
            when = f'{day(e.at)} <span>{when}</span>'
        text = '\n'.join(block_html(e, n) for n in range(len(e.blocks)))
        rows.append(f'''<article class="row" id="{e.id}" {ink(e.at)}{gap}>
<a class="margin" href="#{e.id}"><time datetime="{e.at.isoformat(timespec="minutes")}">{when}</time></a>
<div class="text" lang="{e.lang}">
{text}
</div>
</article>''')
    if not rows:
        rows = ['<p class="row blank"><span class="caret"></span><span class="unseen">Nothing written yet.</span></p>']
    return page(out, path='/', title='Vincent Nap', kind='stream', nav=nav, main='\n'.join(rows))


def delta(entries, categories):
    """The stream on the left, newest on top and as long as the writing is; what was cut from
    it runs to the categories on the right. Fresh ink lies over dry."""
    bed, runs = defaultdict(list), defaultdict(list)
    thin = min(1, math.sqrt(40 / sum(len(c.scraps) for c in categories)))
    lengths = [max(e.words, 20) for e in entries]
    y, top = 0, {}
    for e, length in zip(entries, lengths):
        height = length / sum(lengths) * 100
        top[e.id] = (y, height)
        bed[dry(e.at)].append(f'<path d="M0 {y:.2f}V{y + height - min(.6, height / 4):.2f}"/>')
        y += height
    for i, c in enumerate(categories):
        end = (i + .5) / len(categories) * 100
        for s in c.scraps:
            start, height = top[s.entry.id]
            before = sum(len(t) for _, t in s.entry.blocks[:s.block]) + (s.start + s.end) / 2
            y = start + height * before / max(1, sum(len(t) for _, t in s.entry.blocks))
            width = max(1.25, thin * min(9, math.sqrt(len(s.text.split()))))
            runs[dry(s.entry.at)].append(f'<path d="M0 {y:.2f}C45 {y:.2f} 55 {end:.2f} 100 {end:.2f}" '
                                         f'stroke-width="{width:.1f}" data-to="{c.slug}"/>')
    runs, bed = (''.join(f'<g data-dry="{n}">{"".join(paths[n])}</g>' for n in sorted(paths, reverse=True))
                 for paths in (runs, bed))
    names = ''.join(f'<li><a href="#{c.slug}">{html.escape(c.name)}</a></li>' for c in categories)
    return f'''<figure class="row delta">
<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
<g>{runs}</g>
<g class="bed">{bed}</g>
</svg>
<ol>{names}</ol>
</figure>'''


def left_out(a, b):
    """The text between two scraps of one entry."""
    blocks = [text for _, text in a.entry.blocks]
    if a.block == b.block:
        return blocks[a.block][a.end:b.start]
    return ' '.join([blocks[a.block][a.end:], *blocks[a.block + 1:b.block], blocks[b.block][:b.start]])


def quotation(scraps):
    """What comes from one entry, as one quotation. The date leads to where it starts in the
    stream, and each "…", where text was left out, to where it goes on."""
    first, lines = scraps[0], []
    for before, s in zip([None, *scraps], scraps):
        if before and left_out(before, s).strip():
            lines.append(f'<p class="skip"><a href="/#{s.id}" aria-label="Where this goes on in the stream">…</a></p>')
        lines.append(f'<p lang="{s.entry.lang}">{inline(curly(s.entry.blocks[s.block][1])[s.start:s.end])}</p>')
    return (f'<blockquote {ink(first.entry.at)}>\n' + '\n'.join(lines)
            + f'\n<footer><a href="/#{first.id}">{day(first.entry.at)}</a></footer>\n</blockquote>')


def scraps_page(out, entries, categories):
    sections = []
    for c in categories:
        scraps = '\n'.join(quotation(list(of_one)) for _, of_one in groupby(c.scraps, key=lambda s: s.entry.id))
        name = html.escape(c.name[0].upper() + c.name[1:])
        sections.append(f'<section class="row" id="{c.slug}">\n<h2 class="margin">{name}</h2>\n'
                        f'<div class="text">\n{scraps}\n</div>\n</section>')
    return page(out, path='/scraps/', title='Scraps, Vincent Nap', kind='blotter',
                nav='<nav aria-label="Stream">Cut from <a href="/">the stream</a></nav>',
                main='\n'.join([delta(entries, categories), *sections]))


def feed(entries):
    items = []
    for e in entries[:50]:
        title = next((t for kind, t in e.blocks if kind == 'title'), day(e.at))
        body = '\n'.join(block_html(e, n, lifted=False) for n in range(len(e.blocks)))
        items.append(f'<entry xml:lang="{e.lang}"><id>{URL}/#{e.id}</id><title>{html.escape(title)}</title>'
                     f'<link href="{URL}/#{e.id}"/><updated>{e.at.isoformat()}</updated>'
                     f'<content type="html">{html.escape(body)}</content></entry>')
    updated = (entries[0].at if entries else NOW.replace(microsecond=0)).isoformat()
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f'<id>{URL}/</id><title>Vincent Nap</title><author><name>Vincent Nap</name></author>\n'
            f'<link href="{URL}/"/><link rel="self" href="{URL}/feed.xml"/><updated>{updated}</updated>\n'
            + '\n'.join(items) + '\n</feed>\n')


def main():
    options = argparse.ArgumentParser(description='Build the site from content/.')
    options.add_argument('--content', type=Path, default=ROOT / 'content')
    options.add_argument('--out', type=Path, default=ROOT / 'site')
    options = options.parse_args()
    out = options.out

    entries = read_stream(options.content / 'stream')
    categories = read_scraps(options.content / 'scraps.toml', entries)
    (out / 'index.html').write_text(stream_page(out, entries, categories), 'utf-8')
    (out / 'feed.xml').write_text(feed(entries), 'utf-8')
    scraps = out / 'scraps' / 'index.html'
    if categories:
        scraps.parent.mkdir(exist_ok=True)
        scraps.write_text(scraps_page(out, entries, categories), 'utf-8')
    elif scraps.exists():
        scraps.unlink()
    print(f'{len(entries)} entries, {sum(e.words for e in entries)} words, '
          f'{sum(len(c.scraps) for c in categories)} scraps in {len(categories)} categories')


if __name__ == '__main__':
    main()
