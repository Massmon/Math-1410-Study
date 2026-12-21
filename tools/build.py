#!/usr/bin/env python3
"""Rebuilds every HTML page of the site from tools/course.json and tools/pages/.
Run from anywhere:  python3 tools/build.py      (standard library only)"""
import json, html, os, re, glob, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
D = json.load(open(os.path.join(HERE, 'course.json'), encoding='utf8'))
for _i in D['items']:  # file sizes are read from disk, so course.json entries can leave them out
    if 'file' in _i and os.path.exists(os.path.join(SITE, _i['file'])): _i['size'] = os.path.getsize(os.path.join(SITE, _i['file']))
ITEMS = {i['id']: i for i in D['items']}
WEEKS = {w['n']: w for w in D['weeks']}
PARTS = [('Vectors & Matrices', range(1, 5)), ('Derivatives', range(5, 9)),
         ('Integrals', range(9, 12)), ('Fields', range(12, 15)), ('After the course', [15])]
e = html.escape
SEARCH = []

ICON = {'video': 'video', 'guide': 'page', 'outline': 'page', 'study': 'page', 'page': 'page', 'link': 'link',
        'bank': 'lock', 'prepquiz': 'lock', 'image': 'image'}
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="i-video" viewBox="0 0 20 20"><rect x="2" y="4" width="16" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8.3 7.4v5.2l4.4-2.6z" fill="currentColor"/></symbol>
<symbol id="i-page" viewBox="0 0 20 20"><path d="M3 4.5h5.2c1 0 1.8.8 1.8 1.8v10c0-1-.8-1.7-1.8-1.7H3zM17 4.5h-5.2c-1 0-1.8.8-1.8 1.8v10c0-1 .8-1.7 1.8-1.7H17z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></symbol>
<symbol id="i-pdf" viewBox="0 0 20 20"><path d="M5 2.5h6.5L16 7v10.5H5zM11.5 2.5V7H16M7.8 11h5.4M7.8 14h5.4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></symbol>
<symbol id="i-image" viewBox="0 0 20 20"><rect x="2.5" y="4" width="15" height="12" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M3 14l4-4 3 3 2.5-2.5L17 14.5" fill="none" stroke="currentColor" stroke-width="1.6"/></symbol>
<symbol id="i-link" viewBox="0 0 20 20"><path d="M8 5H4v11h11v-4M11 4h5v5M16 4l-7 7" fill="none" stroke="currentColor" stroke-width="1.6"/></symbol>
<symbol id="i-lock" viewBox="0 0 20 20"><rect x="4" y="9" width="12" height="8" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M6.8 9V6.5a3.2 3.2 0 016.4 0V9" fill="none" stroke="currentColor" stroke-width="1.6"/></symbol>
<symbol id="i-dl" viewBox="0 0 20 20"><path d="M10 3v9M6.2 8.6L10 12.4l3.8-3.8M4 16.5h12" fill="none" stroke="currentColor" stroke-width="1.8"/></symbol>
</defs></svg>'''


def icon(n):
    return f'<svg class="icon" aria-hidden="true"><use href="#i-{n}"/></svg>'


def size(b):
    return f'{b/1e6:.1f} MB' if b >= 1e6 else f'{max(1, round(b/1e3))} KB'


def week_url(n):
    return 'weeks/the-end.html' if n == 15 else f'weeks/week-{n:02d}.html'


def week_name(n):
    return 'The End' if n == 15 else f'Week {n}'


def href(i, root):
    if 'file' in i: return root + i['file']
    if 'page' in i: return root + ('kat/' if i['src'] == 'kat' else 'canvas/pages/') + i['page'] + '.html'
    return e(i['url'])


def res(i, root, week=None, title=None):
    """One resource row: icon, title, details, download button."""
    kind, out = i['kind'], i.get('url') or i.get('file')
    meta = []
    if 'file' in i:
        meta.append(i['file'].rsplit('.', 1)[1].upper())
        if i.get('pages'): meta.append(f"{i['pages']} page" + 's' * (i['pages'] > 1))
        meta.append(size(i['size']))
    if kind == 'video': meta.append('YouTube playlist')
    if i.get('note'): meta.append(i['note'])
    if i.get('kat_label'): meta.append('Kat labeled it ' + i['kat_label'])
    h = href(i, root)
    start = (i.get('start') or {}).get(str(week))
    if start:
        h += f'#page={start}'; meta.append(f'this week starts on page {start}')
    dl = f'<a class="dl" href="{root}{i["file"]}" download aria-label="Download {e(title or i["title"])}">{icon("dl")}<span>Download</span></a>' if 'file' in i else ''
    topics = f'<p class="topics">{e(i["topics"])}</p>' if i.get('topics') else ''
    return (f'<li class="res">{icon(ICON.get(kind, "image" if out and out.endswith(".png") else "pdf"))}<div class="res-main">'
            f'<a class="res-title" href="{h}"{" target=_blank rel=noopener" if out else ""}>{e(title or i["title"])}</a>{topics}'
            f'<p class="meta">{e(", ".join(meta))}</p></div>{dl}</li>').replace('<p class="meta"></p>', '')


def reslist(items, root, week=None, empty=''):
    if not items: return f'<p class="empty">{empty}</p>' if empty else ''
    return '<ul class="reslist">' + ''.join(res(i, root, week) if isinstance(i, dict) else i for i in items) + '</ul>'


def zipbtn(label, name, files, cls=''):
    total = sum(f['size'] for f in files)
    data = e(json.dumps([[f['file'], f['zip'], f['size']] for f in files]), quote=True)
    return f'<button class="zip {cls}" data-name="{e(name)}" data-files="{data}">{icon("dl")}<span>{e(label)}</span> <small>{len(files)} files, {size(total)}</small></button>'


def entry(i, folder=''):
    return dict(file=i['file'], size=i['size'], zip=folder + os.path.basename(i['file']))


def shell(path, title, body, active='', math=False, crumbs=None):
    root = '../' * path.count('/')
    def a(u, t, k): return f'<li><a href="{root}{u}"{" aria-current=page" if k == active else ""}>{t}</a></li>'
    nav = '<ul>' + a('index.html', 'Home', 'home') + '</ul><h2>By week</h2><ul class="weeks">'
    for n in range(1, 15):
        nav += a(week_url(n), f'<b>{n}</b> {e(WEEKS[n]["title"])}', f'w{n}')
    nav += a(week_url(15), '<b></b> The End (epilogue)', 'w15') + '</ul><h2>For exams</h2><ul>'
    nav += a('practice.html', 'Quizzes &amp; practice', 'practice') + a('final-review.html', 'Final exam review', 'final')
    nav += '</ul><h2 class="t-canvas">Canvas only</h2><ul>' + a('canvas/index.html', 'All Canvas modules', 'canvas') + a('canvas/pages/syllabus.html', 'Syllabus', 'syllabus') + a('canvas/announcements.html', 'Announcements', 'ann')
    nav += '</ul><h2 class="t-kat">Kat only</h2><ul>' + a('kat/index.html', "All of Kat's notes", 'kat') + '</ul>'
    crumb = ''
    if crumbs:
        crumb = '<nav class="crumbs" aria-label="Breadcrumb">' + ' <span>/</span> '.join(f'<a href="{root}{u}">{e(t)}</a>' for u, t in crumbs) + '</nav>'
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{e(title)} | MATH 1410 study site</title>
<link rel="icon" href="{root}assets/favicon.svg">{f'<link rel="stylesheet" href="{root}assets/katex/katex.min.css">' if math else ''}
<link rel="stylesheet" href="{root}assets/style.css"></head>
<body data-root="{root}">{SPRITE}<a class="skip" href="#main">Skip to content</a>
<header class="top"><button class="menu" aria-expanded="false" aria-controls="side">Menu</button><a class="brand" href="{root}index.html">MATH 1410 <span>study site</span></a>
<div class="search"><input id="q" type="search" placeholder="Search the site" aria-label="Search the site" autocomplete="off"><div id="hits" hidden></div></div></header>
<div class="layout"><nav id="side" class="side" aria-label="Course">{nav}</nav>
<main id="main">{crumb}{body}</main></div>
<footer>Student-made study archive. Not run by or affiliated with Penn, the Math Department or Canvas. Course material belongs to the MATH 1410 instructors, and the notes belong to Kat.</footer>
<script src="{root}assets/search-index.js" defer></script><script src="{root}assets/app.js" defer></script></body></html>'''
    p = os.path.join(SITE, path)
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, 'w', encoding='utf8').write(doc)


def fragment(slug, root):
    return open(os.path.join(HERE, 'pages', slug + '.html'), encoding='utf8').read().replace('{{root}}', root)


def text(h):
    h = re.sub(r'<annotation.*?</annotation>|<span class="katex-html".*?(?=</span></span></span>)', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def find(**k):
    def ok(i):
        return all((v in i.get('weeks', []) if q == 'week' else i.get(q) in v if isinstance(v, (set, list, tuple)) else i.get(q) == v) for q, v in k.items())
    return [i for i in D['items'] if ok(i)]


def index(title, url, src, where, words=''):
    SEARCH.append([title, url, src, where, words])


def chapter_label(row):
    a = [x.split('.')[1] for x in row['ids']]
    if a[0] == 'interlude': return f"Vol {row['ids'][0][0]} Interlude"
    return f"Vol {row['ids'][0][0]}, Ch {' & '.join(a)}"


# ------------------------------------------------------------------ week pages
def build_week(n):
    w, root = WEEKS[n], '../'
    allitems = find(week=n)
    outline = next(iter(find(week=n, kind='outline')), None)
    files = {s: [entry(i) for i in sorted(allitems, key=lambda i: i.get('file', '')) if i['src'] == s and 'file' in i] for s in ('canvas', 'kat')}
    fin = ITEMS['final-review']
    jump = fin['jump'].get(str(n))

    def pair(label, sub, c, k, extra=''):
        if n == 15: return f'<section class="row solo"><h3>{label}{f"<span>{sub}</span>" if sub else ""}</h3><div class="cell canvas">{c}</div></section>'
        return (f'<section class="row {extra}"><h3>{label}{f"<span>{sub}</span>" if sub else ""}</h3><div class="cell canvas"><p class="who">Canvas</p>{c}</div>'
                f'<div class="cell kat"><p class="who">Kat</p>{k}</div></section>')
    rows = ''
    for r in w['rows']:
        ids = set(r['ids'])
        c = [i for i in find(src='canvas', group='chapter') if ids & set(i['ch'])]
        c.sort(key=lambda i: i['kind'] != 'video')
        k = [i for i in find(src='kat', group='chapter') if ids & set(i['ch'])]
        k = [res(i, root, title='Notebook: ' + i['title'].replace(' / ', ' and ')) for i in k]
        c = [res(i, root, title='Video: ' + i['title'] if i['kind'] == 'video' else None) for i in c]
        rows += pair(e(r['title'].replace(' / ', ' and ')), chapter_label(r) + (', optional bonus' if r['bonus'] else ''), reslist(c, root), reslist(k, root, empty='No notebook page for this one.'))
    cl_c, cl_k = find(week=n, src='canvas', group='class'), find(week=n, src='kat', group='class')
    order = ['recitation', 'lecture', 'oh', 'extra']
    cl_k.sort(key=lambda i: order.index(i['kind']))
    klass = pair('Class, recitation &amp; office hours', '', reslist(cl_c, root, n, 'The export stops at Oct 29, so there are no slides for this week.'), reslist(cl_k, root, n, 'Nothing for this week.')) if cl_c or cl_k else ''
    order = ['study', 'practice', 'worked', 'solutions', 'bank', 'prepquiz']
    qz = sorted(find(week=n, src='canvas', group='quiz'), key=lambda i: order.index(i['kind']))
    kq = []
    if jump:
        end = min([v for v in fin['jump'].values() if v > jump], default=fin['pages'] + 1) - 1
        kq = [f'<li class="res">{icon("pdf")}<div class="res-main"><a class="res-title" href="{root}{fin["file"]}#page={jump}" target="_blank" rel="noopener">Final review, Week {n} section</a><p class="meta">Page{"s" if end>jump else ""} {jump}{f" to {end}" if end > jump else ""} of the {fin["pages"]}-page PDF</p></div></li>']
    quiz = pair('Quiz prep', '', reslist(qz, root, n), reslist(kq, root)) if qz or kq else ''
    btn = ''
    lab = week_name(n)
    if files['canvas'] or files['kat']:
        both = [dict(f, zip=('Canvas/' if s == 'canvas' else 'Kat/') + f['zip']) for s in files for f in files[s]]
        btn = '<div class="zips">'
        if files['canvas'] and files['kat']: btn += zipbtn(f'Download all of {lab}', f'MATH1410 {lab}', both)
        if files['canvas']: btn += zipbtn('Canvas files', f'MATH1410 {lab} Canvas', files['canvas'], 'z-canvas')
        if files['kat']: btn += zipbtn("Kat's files", f'MATH1410 {lab} Kat', files['kat'], 'z-kat')
        btn += '<p class="zipmsg" role="status"></p></div>'
    katnote = f'TA notes from Spring 2023. Kat counted from Week 0, so she calls this Week {n-1}.' if n < 15 else 'TA notes from Spring 2023'
    pn = ''.join([f'<a href="{root}{week_url(n-1)}">&larr; {week_name(n-1)}: {e(WEEKS[n-1]["title"])}</a>' if n > 1 else '<span></span>',
                  f'<a href="{root}{week_url(n+1)}">{week_name(n+1) + ": " + e(WEEKS[n+1]["title"]) if n < 14 else "The End"} &rarr;</a>' if n < 15 else '<span></span>'])
    name = e(w['title']) if n < 15 else 'The End'
    o = f'<details class="outline"><summary>Topics and learning objectives</summary><div class="prose">{fragment(outline["page"], root)}</div></details>' if outline else ''
    body = (f'<h1>{f"<span>Week {n}</span> " if n < 15 else ""}{name}</h1>{btn}{o}'
            f'<div class="board{" one" if n == 15 else ""}"><div class="heads"><div class="head canvas"><h2>Canvas</h2><p>Official course material, Fall 2026</p></div>'
            + (f'<div class="head kat"><h2>Kat</h2><p>{katnote}</p></div>' if n < 15 else '') + f'</div>{rows}{klass}{quiz}</div><nav class="pn" aria-label="Weeks">{pn}</nav>')
    shell(week_url(n), f'Week {n}: {w["title"]}' if n < 15 else 'The End', body, f'w{n}', math=True)
    index(f'{week_name(n)}: {w["title"]}' if n < 15 else 'The End (epilogue)', week_url(n), 'both', 'Week page', text(fragment(outline['page'], '')) if outline else '')


# ------------------------------------------------------------------ Canvas reading pages
def build_pages():
    seq = [i for m in D['modules'] for x in m['items'] if 'item' in x for i in [ITEMS[x['item']]] if 'page' in i]
    done = set()
    for i in seq + [ITEMS[a] for a in D['admin']]:
        if i['id'] in done: continue
        done.add(i['id'])
        root, wk = '../../', (i.get('weeks') or [None])[0]
        frag = fragment(i['page'], root)
        crumbs = [(week_url(wk), week_name(wk))] if wk else [('canvas/index.html', 'All Canvas modules')]
        rel = ''
        if i.get('ch'):
            other = [o for o in D['items'] if o['id'] != i['id'] and set(o.get('ch', [])) & set(i['ch'])]
            cv, kt = [o for o in other if o['src'] == 'canvas'], [o for o in other if o['src'] == 'kat']
            rel = '<aside class="same"><h2>Same chapter</h2><div class="cell canvas"><p class="who">Canvas</p>' + reslist(cv, root) + '</div><div class="cell kat"><p class="who">Kat</p>' + reslist(kt, root, empty='No notebook page for this one.') + '</div></aside>'
        wkseq = [x for x in seq if wk and wk in x['weeks']]
        pn = ''
        if i in wkseq:
            k = wkseq.index(i)
            pv, nx = (wkseq[k-1] if k else None), (wkseq[k+1] if k + 1 < len(wkseq) else None)
            pn = '<nav class="pn" aria-label="Pages">' + (f'<a href="{pv["page"]}.html">&larr; {e(pv["title"])}</a>' if pv else '<span></span>') + (f'<a href="{nx["page"]}.html">{e(nx["title"])} &rarr;</a>' if nx else '<span></span>') + '</nav>'
        t = i['title'] + (f': {" and ".join(dict.fromkeys(c for c in (chtitle(c) for c in i["ch"]) if c))}' if i['kind'] == 'guide' and i['title'].startswith('Watching') else '')
        if i['kind'] == 'outline': t = f'{week_name(wk)}: topics & learning objectives'
        shell(f'canvas/pages/{i["page"]}.html', t, f'<p class="tag canvas">Canvas</p><h1>{e(t)}</h1><div class="prose">{frag}</div>{rel}{pn}',
              i['id'] if i['id'] == 'syllabus' else f'w{wk}' if wk else 'canvas', math='class="katex' in frag, crumbs=crumbs)
        index(t, f'canvas/pages/{i["page"]}.html', 'canvas', week_name(wk) if wk else 'Course info', text(frag)[:6000])


def chtitle(c):
    return next((r['title'].split(' / ')[r['ids'].index(c)] for w in D['weeks'] for r in w['rows'] if c in r['ids']), None)


def build_canvas():
    root = '../'
    out = '<p class="tag canvas">Canvas only</p><h1>All Canvas modules</h1><p class="lead">Every module in its original Canvas order, exported Oct 29, 2026. Nothing from Kat is on this page.</p>'
    cf = [i for i in D['items'] if i['src'] == 'canvas' and 'file' in i]
    def zf(i): return entry(i, i['file'].split('/')[2] + '/')
    out += '<div class="zips">' + zipbtn('Download every Canvas file', 'MATH1410 Canvas files', [zf(i) for i in cf], 'z-canvas') + '<p class="zipmsg" role="status"></p></div>'
    used = {x['item'] for m in D['modules'] for x in m['items'] if 'item' in x}
    for m in D['modules']:
        wk = m['week']
        name = m['name'].replace(' : TO DO', '').title() if wk and wk < 15 else {'admin stuff': 'Admin stuff', 'THE END': 'The End', 'RESOURCES': 'Resources'}[m['name']]
        li = ''
        for x in m['items']:
            if 'header' in x: li += f'<li class="mh">{e(x["header"])}</li>'
            elif 'text' in x: li += f'<li class="res">{icon("pdf")}<div class="res-main"><span class="res-title off">{e(x["text"])}</span><p class="meta">{e(x["note"])}</p></div></li>'
            else:
                i = ITEMS[x['item']]
                r = res(i, root, title=f'Week {i["weeks"][0]} lecture slides' if i['kind'] == 'slides' else x.get('as'))
                li += r.replace('class="res"', 'class="res in"') if x.get('indent') else r
        extra = [i for i in cf if wk in i['weeks'] and i['id'] not in used] if wk else []
        if extra: li += '<li class="mh">From the Files tab</li>' + ''.join(res(i, root) for i in extra)
        if m['name'] == 'admin stuff': li += '<li class="mh">Course info</li>' + ''.join(res(ITEMS[a], root) for a in D['admin']) + f'<li class="res">{icon("page")}<div class="res-main"><a class="res-title" href="announcements.html">Announcements</a></div></li>'
        title = f'{e(name)}: {e(WEEKS[wk]["title"])}' if wk and wk < 15 else e(name)
        go_label = "Week page with Kat's notes" if wk and wk < 15 else 'Week page'
        go = f'<a class="go" href="{root}{week_url(wk)}">{go_label}</a>' if wk else ''
        out += f'<details class="module" id="m{m["week"] or slug(m["name"])}"><summary>{title}</summary>{go}<ul class="reslist">{li}</ul></details>'
    figs = find(group='figure')
    out += '<details class="module" id="files"><summary>Loose files and figures</summary><p class="pad">Pictures left in the Files tab, mostly from older quiz questions, plus one old review packet.</p><ul class="reslist">' + res(ITEMS['math-114-final-review'], root) + '</ul><div class="figs">'
    out += ''.join(f'<a href="{root}{i["file"]}" target="_blank" rel="noopener"><img src="{root}{i["file"]}" alt="" loading="lazy"><span>{e(i["title"])}</span></a>' for i in figs) + '</div></details>'
    shell('canvas/index.html', 'All Canvas modules', out, 'canvas')
    ann = '<p class="tag canvas">Canvas only</p><h1>Announcements</h1><p class="lead">Newest first. The quiz results posts give the A, B and C cutoffs and what the instructors were looking for.</p>'
    M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    for a in D['announcements']:
        d = f'{M[int(a["date"][5:7])-1]} {int(a["date"][8:])}'
        f = fragment(a['page'], root)
        ann += f'<details class="module" id="{a["page"]}"><summary>{e(a["title"])}<small>{d}, {e(a["by"])}</small></summary><div class="prose pad">{f}</div></details>'
        index(a['title'], f'canvas/announcements.html#{a["page"]}', 'canvas', 'Announcement, ' + d, text(f)[:3000])
    shell('canvas/announcements.html', 'Announcements', ann, 'ann')


def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def build_kat():
    root = '../'
    k = [i for i in D['items'] if i['src'] == 'kat']
    def zf(items): return [entry(i) for i in items]
    out = f'''<p class="tag kat">Kat only</p><h1>All of Kat's notes</h1><p class="lead">Handwritten notes from Kat, who TA'd MATH 1410 in Spring 2023. Nothing from Canvas is on this page. Start with <a href="kat-note-on-the-notes.html">her note on how to use them</a>.</p>
<p class="callout kat"><b>Week numbers:</b> Kat's course started at Week 0, so her Week 4 is Canvas Week 5. Everything here is sorted by the Canvas week, and her own label is shown next to each file.</p>
<nav class="jump" aria-label="On this page"><a href="#final">Final review</a><a href="#recitation">Recitations</a><a href="#oh">Office hours</a><a href="#notebook">Notebook</a><a href="#extra">Extra notes</a></nav>'''
    def sec(id, title, sub, items, zname):
        return f'<section class="ksec" id="{id}"><h2>{title}</h2><p>{sub}</p><div class="zips">{zipbtn("Download these", zname, zf(items), "z-kat")}<p class="zipmsg" role="status"></p></div>'
    fin = find(group='final', src='kat')
    out += sec('final', 'Final exam review', 'One PDF covers all 14 weeks. The other is a problem session.', fin, 'MATH1410 Kat final review') + reslist(fin, root) + '</section>'
    def byweek(items):
        items = sorted(items, key=lambda i: i['weeks'][0])
        h, last = '<ul class="reslist">', None
        for i in items:
            lab = ' and '.join(str(x) for x in i['weeks'])
            t = f'Week{"s" if len(i["weeks"]) > 1 else ""} {lab}: ' + (' and '.join(WEEKS[x]['title'] for x in i['weeks']) if i['kind'] in ('recitation',) else i['title'])
            h += res(i, root, title=t)
        return h + '</ul>'
    out += sec('recitation', 'Recitation notes', 'Full notes for each week with worked examples.', find(kind='recitation'), 'MATH1410 Kat recitations') + byweek(find(kind='recitation')) + '</section>'
    out += sec('oh', 'Office hours', 'Problems students brought in, many from the PrepQuizzes (P.Q.) and practice problems (P.P.).', find(kind='oh'), 'MATH1410 Kat office hours') + byweek(find(kind='oh')) + '</section>'
    nb = find(kind='notebook')
    nb.sort(key=lambda i: [int(x) for x in i['ch'][0].split('.')])
    out += sec('notebook', 'Notebook', 'Scans of the notebook Kat kept when she took the course, one PDF per Calculus BLUE chapter.', nb, 'MATH1410 Kat notebook')
    for v, t in zip('1234', ['Vectors & Matrices', 'Derivatives', 'Integrals', 'Fields']):
        vi = [i for i in nb if i['ch'][0][0] == v]
        out += f'<details class="module" id="vol{v}"><summary>Volume {v}: {e(t)}<small>{len(vi)} PDFs</small></summary><div class="zips pad">{zipbtn(f"Download Volume {v}", f"MATH1410 Kat notebook Vol {v}", zf(vi), "z-kat")}<p class="zipmsg" role="status"></p></div><ul class="reslist">'
        for i in vi:
            out += res(dict(i, note=f'Week {i["weeks"][0]}'), root, title='Ch ' + ' & '.join(c.split('.')[1] for c in i['ch']) + ': ' + i['title'].replace(' / ', ' and '))
        out += '</ul></details>'
    ex = find(kind=('extra', 'lecture'))
    ex = [i for i in ex if i['src'] == 'kat']
    out += '</section>' + sec('extra', 'Extra notes', 'One-off explanations and a 2024 lecture.', ex, 'MATH1410 Kat extra notes') + byweek(ex) + '</section>'
    shell('kat/index.html', "All of Kat's notes", out, 'kat')
    n = fragment('kat-note-on-the-notes', root)
    shell('kat/kat-note-on-the-notes.html', "Kat's note on the notes", f'<p class="tag kat">Kat</p><h1>Kat\'s note on the notes</h1><div class="prose">{n}</div>', 'kat', crumbs=[('kat/index.html', "All of Kat's notes")])
    index("Kat's note on the notes", 'kat/kat-note-on-the-notes.html', 'kat', 'Study advice', text(n))


def build_practice():
    root = ''
    out = '<h1>Quizzes &amp; practice</h1><p class="lead">Every practice sheet and quiz solution in one place. Quizzes covered the current week plus the two before it.</p>'
    pr = [i for i in find(group='quiz', src='canvas') if 'file' in i]
    out += '<div class="zips">' + zipbtn('Download all practice files', 'MATH1410 quizzes and practice', [entry(i) for i in pr + [ITEMS['math-114-final-review']]], 'z-canvas') + '<p class="zipmsg" role="status"></p></div>'
    out += '<p class="callout canvas"><b>What is missing:</b> the questions inside the PrepQuizzes and practice problem banks were not in the Canvas export, so those link to Canvas and need a Penn login. The export is from Oct 29, so solutions stop at Quiz 9. Weeks 3 and 6 had no quiz.</p><div class="ptable">'
    for n in range(1, 15):
        q = find(week=n, group='quiz', src='canvas')
        f = [i for i in q if 'file' in i]; o = [i for i in q if i['kind'] in ('study', 'bank')]
        out += f'<section class="prow"><h2><a href="{week_url(n)}">Week {n}</a><span>{e(WEEKS[n]["title"])}</span></h2><div>{reslist(f, root, empty="No files for this week.")}</div><div>{reslist(o, root)}</div></section>'
    shell('practice.html', 'Quizzes & practice', out + '</div>', 'practice')


def build_final():
    fin = ITEMS['final-review']
    j = fin['jump']
    out = '<h1>Final exam review</h1><p class="lead">The final covers all 14 weeks. Pick a week to open Kat\'s review at that page.</p><section class="cell kat big"><p class="who">Kat</p>'
    out += reslist([fin, ITEMS['final-review-anna']], '') + '<ol class="jumpgrid">'
    for n in range(1, 15):
        out += f'<li><a href="{fin["file"]}#page={j[str(n)]}" target="_blank" rel="noopener"><b>Week {n}</b> {e(WEEKS[n]["title"])} <small>p. {j[str(n)]}</small></a></li>'
    out += '</ol></section><section class="cell canvas big"><p class="who">Canvas</p>' + reslist([ITEMS['math-114-final-review'], f'<li class="res">{icon("page")}<div class="res-main"><a class="res-title" href="practice.html">All quizzes, solutions and practice sheets</a></div></li>'], '')
    out += '<h2>Study guides</h2><ul class="cols">' + ''.join(f'<li><a href="canvas/pages/{i["page"]}.html">{e(i["title"])}</a></li>' for i in find(kind='study')) + '</ul></section>'
    shell('final-review.html', 'Final exam review', out, 'final')


def build_home():
    out = '''<h1>MATH 1410: Calculus, Part II</h1><p class="lead">The Fall 2026 Canvas site (as of Oct 29) and Kat's TA notes, matched up week by week.</p>
<div class="legend"><a class="cell canvas" href="canvas/index.html"><b>Canvas</b> Official videos, watching guides, slides, study guides, quizzes and solutions</a><a class="cell kat" href="kat/index.html"><b>Kat</b> Handwritten notebook, recitation notes, office hours and final review from a former TA</a></div>'''
    for t, ns in PARTS:
        out += f'<h2 class="part">{e(t)}</h2><ol class="wk">'
        for n in ns:
            w = WEEKS[n]
            c = len([i for i in find(week=n, src='canvas') if i['kind'] != 'outline']); k = len(find(week=n, src='kat')) + (n < 15)
            tops = ', '.join(r['title'].replace(' / ', ', ') for r in w['rows'] if not r['bonus'] and 'Interlude' not in r['title']) or 'Fluids, electromagnetics, data, and calculus in n dimensions'
            out += f'<li><a href="{week_url(n)}"><span class="n">{n if n < 15 else ""}</span><span class="t"><b>{e(w["title"]) if n < 15 else "The End"}</b><span>{e(tops)}</span></span><span class="cnt"><span class="t-canvas">Canvas {c}</span>{f"<span class=t-kat>Kat {k}</span>" if n < 15 else ""}</span></a></li>'
        out += '</ol>'
    out += '<h2 class="part">For exams</h2><ol class="wk"><li><a href="final-review.html"><span class="n"></span><span class="t"><b>Final exam review</b><span>Kat\'s 54-page review with a jump link for every week</span></span></a></li><li><a href="practice.html"><span class="n"></span><span class="t"><b>Quizzes &amp; practice</b><span>All practice sheets and quiz solutions</span></span></a></li></ol>'
    shell('index.html', 'Home', out, 'home')


def main():
    for d in ('weeks', 'canvas', 'kat'): shutil.rmtree(os.path.join(SITE, d), ignore_errors=True)
    for n in WEEKS: build_week(n)
    build_pages(); build_canvas(); build_kat(); build_practice(); build_final(); build_home()
    for i in D['items']:
        if i['kind'] in ('outline', 'guide', 'study', 'page', 'image', 'prepquiz') or i['src'] == 'canvas' and 'page' in i: continue
        wk = i.get('weeks') or []
        t = {'notebook': 'Notebook: ', 'video': 'Video: '}.get(i['kind'], '') + i['title'].replace(' / ', ' and ') + (f' ({week_name(wk[0])})' if i['kind'] in ('recitation', 'slides') else '')
        index(t, i.get('file') or i['url'], i['src'], ' and '.join(week_name(x) for x in wk) or ('Final review' if i['group'] == 'final' else 'Resources'), i.get('topics', '') + ' ' + ' '.join('chapter ' + c for c in i.get('ch', [])))
    json_ = json.dumps(SEARCH, ensure_ascii=False).replace('</', '<\\/')
    open(os.path.join(SITE, 'assets', 'search-index.js'), 'w', encoding='utf8').write('window.INDEX=' + json_ + ';\n')
    open(os.path.join(SITE, '.nojekyll'), 'w').close()
    missing = [i['file'] for i in D['items'] if 'file' in i and not os.path.exists(os.path.join(SITE, i['file']))]
    print('Built', len([p for p in glob.glob(SITE + '/**/*.html', recursive=True) if '/tools/' not in p]), 'pages,', len(SEARCH), 'search entries.', f'MISSING FILES: {missing}' if missing else '')


if __name__ == '__main__':
    main()
