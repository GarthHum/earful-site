#!/usr/bin/env python3
"""Makes help.html and privacy.html from the app's own documents.

    python3 make-pages.py /path/to/Earful/docs

Bold is left out on purpose: VoiceOver can read a sentence with bold words in pieces.
"""
import html
import pathlib
import re
import sys

docs = pathlib.Path(sys.argv[1])
site = pathlib.Path(__file__).resolve().parent


def inline(text):
    text = html.escape(text.replace('**', ''), quote=False)
    return re.sub(r'([A-Za-z0-9._-]+@earfulaudioplayer\.com)', r'<a href="mailto:\1">\1</a>', text)


def page(title, description, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Earful: Audio Player</title>
<meta name="description" content="{description}">
<link rel="icon" href="icon.png" type="image/png">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to the main content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="./">Earful: Audio Player</a>
    <nav aria-label="Main">
      <ul>
        <li><a href="./">Home</a></li>
        <li><a href="help.html">Help</a></li>
        <li><a href="privacy.html">Privacy</a></li>
      </ul>
    </nav>
  </div>
</header>
<main id="main">
<div class="wrap">
<article>
{body}
</article>
</div>
</main>
<footer>
  <div class="wrap">
    <ul class="links">
      <li><a href="./">Home</a></li>
      <li><a href="mailto:support@earfulaudioplayer.com">Email support@earfulaudioplayer.com</a></li>
    </ul>
  </div>
</footer>
</body>
</html>
'''


def blocks(lines):
    """HTML for headings, bullets, numbered steps and paragraphs."""
    out, open_list = [], None

    def close():
        nonlocal open_list
        if open_list:
            out.append(f'</{open_list}>')
            open_list = None

    for kind, text in lines:
        if kind in ('ul', 'ol'):
            if open_list != kind:
                close()
                out.append(f'<{kind}>')
                open_list = kind
            out.append(f'<li>{inline(text)}</li>')
        else:
            close()
            out.append(f'<{kind}>{inline(text)}</{kind}>')
    close()
    return out


def help_page():
    source = (docs / 'user-guide.md').read_text()
    # History and repository details that mean nothing on the website.
    for old, new in [(' (called Book Club Player until build 54)', ''),
                     ('; they are credited in the docs folder', ' from BigSoundBank')]:
        source = source.replace(old, new)
    intro, topics = [], []
    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith('# '):
            continue
        if line.startswith('## '):
            topics.append((re.sub(r'^\d+\.\s+', '', line[3:]), []))
            continue
        if line.startswith('### '):
            block = ('h3', line[4:])
        elif line.startswith('- '):
            block = ('ul', line[2:])
        elif re.match(r'\d+\.\s', line):
            block = ('ol', re.sub(r'^\d+\.\s+', '', line))
        else:
            block = ('p', line)
        (topics[-1][1] if topics else intro).append(block)
    topics = [t for t in topics if t[0] != 'Contents']

    def anchor(title):
        return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')

    body = ['<h1>Earful user guide</h1>', *blocks(intro),
            '<h2 id="contents">Contents</h2>', '<ol class="contents">',
            *[f'<li><a href="#{anchor(t)}">{inline(t)}</a></li>' for t, _ in topics], '</ol>']
    for title, content in topics:
        body += [f'<h2 id="{anchor(title)}">{inline(title)}</h2>', *blocks(content),
                 '<p><a class="block" href="#contents">Back to contents</a></p>']
    (site / 'help.html').write_text(page('User guide', 'How to use Earful on iPhone, iPad and Mac.', '\n'.join(body)))
    print('help.html:', len(topics), 'topics')


def privacy_page():
    lines = (docs / 'privacy-policy.md').read_text().splitlines()
    title = lines[0].lstrip('# ').strip()
    found, para = [], []

    def flush():
        if para:
            found.append(('p', ' '.join(para)))
            para.clear()

    for line in lines[1:]:
        if line.startswith('## '):
            flush()
            found.append(('h2', line[3:]))
        elif line.startswith('- '):
            flush()
            found.append(('ul', line[2:]))
        elif not line.strip():
            flush()
        elif line.startswith(('Questions about privacy', 'General help')):
            flush()
            found.append(('p', line))
        else:
            para.append(line.strip())
    flush()
    body = [f'<h1>{inline(title)}</h1>', *blocks(found)]
    (site / 'privacy.html').write_text(page(html.escape(title), 'What Earful does and does not do with your information.', '\n'.join(body)))
    print('privacy.html written')


help_page()
privacy_page()
