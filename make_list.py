#!/usr/bin/env python3
"""Copies the papers and the CV from papers.js into index.html as plain text.

    python3 make_list.py

Run it after editing papers.js. Visitors see the page that is drawn from papers.js;
the copy is for search engines and browsers that do not run scripts.
"""
import html, json, pathlib, re

here = pathlib.Path(__file__).resolve().parent
data = (here / 'papers.js').read_text(encoding='utf-8')
page = (here / 'index.html').read_text(encoding='utf-8')
esc = html.escape


def read(name):
    """One `const NAME = [ ... ];` from papers.js."""
    body = re.search(rf'^const {name} = (\[.*?^\]);', data, re.S | re.M).group(1)
    # keep the texts, drop comments and trailing commas, put quotes around the field names
    part = re.compile(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/|([A-Za-z_]\w*)(?=\s*:)|,(?=\s*[\]}])', re.S)
    return json.loads(part.sub(lambda m: m.group(1) or (f'"{m.group(2)}"' if m.group(2) else ''), body))


def put(name, rows):
    """Replaces what is inside the element with this id."""
    global page
    page, n = re.subn(rf'(<(\w+)[^>]* id="{name}"[^>]*>).*?(</\2>)', lambda m: m.group(1) + rows + m.group(3), page, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f'index.html has no element with id="{name}"')


def lines(items):
    return ''.join('\n    <li>' + x + '</li>' for x in items) + '\n  '


papers, career, awards = read('PAPERS'), read('CAREER'), read('AWARDS')
put('sum', f'All {len(papers)} papers')
put('list', lines('<div><h3>{}</h3><p>{}</p><small>{}</small><p class="m"><b>{} {}</b> {}</p></div>'.format(
    esc(p['title']), esc(p['say']), esc(p['authors']), esc(p['venue']), p['year'],
    ' '.join(f'<a href="{esc(url)}">{esc(label)}</a>' for label, url in p['links'].items())) for p in papers))
put('career', lines(f'<span></span><div><h3>{esc(what)}</h3><p>{esc(who)}</p></div><p class="m"><b>{esc(when)}</b></p>' for when, _, what, who, _ in career))
put('awards', lines(f'<span>{year}</span><span><b>{esc(what)}</b>, {esc(where)}</span>' for year, what, where in awards))
put('service', lines(map(esc, read('SERVICE'))))
put('teaching', lines(map(esc, read('TEACHING'))))
(here / 'index.html').write_text(page, encoding='utf-8')
print(f'index.html now holds {len(papers)} papers, {len(career)} positions and {len(awards)} awards as plain text')
