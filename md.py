"""Small markdown-to-HTML converter for the text carried over from the old WordPress site.
Input files are untrusted data from a crawl: they are only parsed as text here."""
import re, html, urllib.parse

TYPOS = {
    'Spector tickets': 'Spectator tickets', 'compeitors': 'competitors', 'IBBJJF': 'IBJJF',
    'Championchips': 'Championships', 'Assocation': 'Association', 'Kids &. Adult': 'Kids & Adult',
    'gives you an a chance': 'gives you a chance', 'youngest to olds.': 'youngest to oldest.',
    'There are television screen in': 'There are television screens in', 'After you match': 'After your match',
    'your childs name': "your child’s name", 'Once you see you name': 'Once you see your name',
    'that would like like moved to': 'you would like to move to',
    'Full competitors is available a month prior the competition': 'The full competitor list is available a month prior to the competition',
    'We also works in conjunction': 'We also work in conjunction', 'on the fist call': 'on the first call',
    'Referee Hand Gentures': 'Referee hand gestures',
}

def slugify(t):
    t = re.sub(r'<[^>]+>', '', t).lower().replace('&amp;', 'and').replace('&', 'and')
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:60] or 'section'

def clean_url(u):
    if 'safelinks.protection.outlook.com' in u:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
        if 'url' in q: u = q['url'][0]
    if 'website-ibjjf-production.s3.amazonaws.com' in u or 'ibjjf.com/rails/active_storage' in u:
        u = 'https://ibjjf.com/uniform'   # the old signed PDF links have expired; the uniform page hosts the same manual
    return u.replace('mailto:support@azbjjf.com', 'mailto:support@azbjjl.com')

def make_inline(link_map):
    def a(m):
        text, u = m.group(1), clean_url(m.group(2).strip())
        internal = re.match(r'https?://(www\.)?azbjjl\.com/([^?#]*)', u)
        if internal:
            slug = internal.group(2).strip('/')
            if slug in link_map: return f'<a href="@@{link_map[slug]}@@">{text}</a>'
        if re.match(r'https?://', text): text = re.sub(r'^https?://(www\.)?', '', text).rstrip('/')
        if u.startswith('mailto:'): return f'<a href="{html.escape(u, True)}">{text}</a>'
        return f'<a href="{html.escape(u, True)}" target="_blank" rel="noopener">{text}</a>'
    def inline(t):
        t = html.escape(t, False)
        t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', t)
        t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', a, t)
        t = re.sub(r'\*\*(.+?)\*\*', lambda m: f'<strong>{m.group(1).strip()}</strong> ', t)
        t = re.sub(r'(?<![\w*])\*([^*\n]+?)\*(?![\w*])', r'<em>\1</em>', t)
        t = re.sub(r'(?<![">/\w.@])(support@azbjjl\.com)(?![^<]*</a>)', r'<a href="mailto:\1">\1</a>', t)
        t = re.sub(r'</strong> ([.,;:!?)])', r'</strong>\1', t)
        return re.sub(r'[ \t]{2,}', ' ', t).replace(' </strong> ', '</strong> ').strip().replace('\n', '<br>')
    return inline

def convert(md, link_map=None, images=None, short_heads=False, title=None):
    """Returns (html, toc) where toc is [(id, text)] for each h2."""
    for a, b in TYPOS.items(): md = md.replace(a, b)
    inline = make_inline(link_map or {})
    blocks = [b.strip() for b in re.split(r'\n\s*\n', md.replace('\xa0', ' ')) if b.strip()]
    out, toc, used, i = [], [], set(), 0
    def hid(text):
        s = slugify(text); k = s; n = 2
        while k in used: k = f'{s}-{n}'; n += 1
        used.add(k); return k
    def h(level, text):
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text).strip().rstrip(':').strip()
        if title and slugify(text) == slugify(title): return
        if text.isupper() or sum(c.isupper() for c in text) > .6 * max(1, sum(c.isalpha() for c in text)):
            text = text[0].upper() + text[1:].lower()
            for w in ('AZBJJL', 'IBJJF', 'BJJ', 'DQ'): text = re.sub(w, w, text, flags=re.I)
            text = re.sub(r'\bno-?gi\b', 'No-Gi', text, flags=re.I); text = re.sub(r'\bgi\b', 'Gi', text, flags=re.I)
        k = hid(text); t = inline(text)
        if level == 2: toc.append((k, re.sub(r'<[^>]+>', '', t)))
        out.append(f'<h{level} id="{k}">{t}</h{level}>')
    while i < len(blocks):
        b = blocks[i]
        if b.startswith('<div') or b.startswith('<table') or b.startswith('<details') or b.startswith('<figure') or b.startswith('<a ') or b.startswith('<p ') or b.startswith('<ol') or b.startswith('<ul'):
            out.append(b); i += 1; continue
        if b.startswith('<iframe') or b.startswith('<form'): i += 1; continue
        m = re.match(r'^(#{1,6})\s+(.*)$', b)
        if m:
            h(2 if len(m.group(1)) <= 2 else 3, m.group(2)); i += 1; continue
        m = re.match(r'^!\[[^\]]*\]\(([^)]*)\)$', b)
        if m:
            u = m.group(1)
            if images and u in images: out.append(f'<figure class="shot"><img src="assets/{images[u]}" alt="" loading="lazy"></figure>')
            i += 1; continue
        m = re.match(r'^!!!\s*([^|]+)\|\s*(.*)$', b, re.S)
        if m:
            out.append(f'<div class="note"><span class="note-k">{m.group(1).strip()}</span><p>{inline(m.group(2))}</p></div>'); i += 1; continue
        if re.match(r'^(-|–)\s+', b) or re.match(r'^\d+\.\s+', b):
            ordered = bool(re.match(r'^\d+\.\s+', b)); items = []
            pat = r'^\d+\.\s+' if ordered else r'^(-|–)\s+'
            while i < len(blocks) and re.match(pat, blocks[i]):
                items.append(re.sub(pat, '', blocks[i])); i += 1
            pm = [re.match(r'^(\d+(?:st|nd|rd|th)):\s*(\d+)\s*points?$', x.strip()) for x in items]
            if all(pm) and len(items) > 2:
                out.append('<ol class="pts">' + ''.join(f'<li><span class="pts-p">{m.group(1)}</span><span class="pts-n">{m.group(2)}<i>pts</i></span></li>' for m in pm) + '</ol>')
            else:
                tag = 'ol' if ordered else 'ul'
                out.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>')
            continue
        if b.startswith('|'):
            rows = []
            while i < len(blocks) and blocks[i].startswith('|'):
                rows += [r for r in blocks[i].split('\n') if r.startswith('|')]; i += 1
            trs = ''.join('<tr>' + ''.join(f'<td>{inline(c.strip())}</td>' for c in r.strip('|').split('|')) + '</tr>' for r in rows)
            out.append(f'<div class="tbl-wrap"><table class="tbl"><tbody>{trs}</tbody></table></div>'); continue
        m = re.match(r'^\*\*([^*]+)\*\*:?$', b)
        if m and len(b) < 110: h(3, m.group(1)); i += 1; continue
        if short_heads and '\n' not in b and len(b) < 64 and not re.search(r'[.!?,]$', b) and not b.startswith('['):
            h(3, b); i += 1; continue
        t = inline(b)
        if t: out.append(f'<p>{t}</p>')
        i += 1
    return '\n'.join(out), toc
