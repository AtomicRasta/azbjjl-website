"""Page content for the AZBJJL site. Text carried over from the old site comes from the crawl in MD/
(converted by md.py); events, tables and new pages are written here."""
import re, json, datetime, html
from md import convert, slugify

import os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
MD = HERE + 'legacy_md/'          # text exported from the old WordPress site
IMG = json.load(open(HERE + 'imgmap.json'))
SC = 'https://azbjjf.smoothcomp.com/en/federation/28/events/upcoming'
RANK = 'https://azbjjf.smoothcomp.com/en/federation/28/ranking/'
ACAD = 'https://azbjjf.smoothcomp.com/en/federation/28/academies/plans'
MAIL = 'support@azbjjl.com'
ARROW = '<svg aria-hidden="true" fill="none" height="20" stroke="currentColor" stroke-width="2.2" viewBox="0 0 20 20" width="20"><path d="M3 10h13M11 4.5 16.5 10 11 15.5"></path></svg>'
PLAY = '<svg aria-hidden="true" fill="currentColor" height="16" viewBox="0 0 20 20" width="16"><path d="M6 3.5v13l11-6.5z"></path></svg>'
PLUS = '<svg aria-hidden="true" fill="none" height="16" stroke="currentColor" stroke-width="2.2" viewBox="0 0 16 16" width="16"><path d="M8 2v12M2 8h12"></path></svg>'

# ---------------------------------------------------------------- events (edit here each season)
EVENTS = [
    dict(n='01', slug='arizona-international-open', name='Arizona International Open', date='2027-03-06', emb='emb_open_dark.png', tag='Opener', img='adult_gi_masters.jpg', reg='open'),
    dict(n='02', slug='grand-canyon-spring-invitational', name='Grand Canyon Spring Invitational', date='2027-05-15', emb='emb_spring_dark.png', tag='Spring', img='kids_gi_girls.jpg', reg=''),
    dict(n='03', slug='arizona-state-jiu-jitsu-championship', name='Arizona State Jiu‑Jitsu Championship', date='2027-07-10', emb='emb_state_dark.png', tag='State title', img='adult_nogi_reach.jpg', reg=''),
    dict(n='04', slug='southwest-classic', name='Southwest Classic', date='2027-10-16', emb='emb_swc_dark.png', tag='Fall', img='kids_nogi_action.jpg', reg=''),
    dict(n='05', slug='grand-canyon-fall-invitational', name='Grand Canyon Fall Invitational', date='2027-12-04', emb='emb_fall_dark.png', tag='Finale', img='adult_gi_action.jpg', reg=''),
]
VENUE = 'Arizona Athletic Grounds, Mesa'
for e in EVENTS:
    d = datetime.date.fromisoformat(e['date']); e['d'] = d
    e['card'] = d.strftime('%b %d'); e['long'] = d.strftime('%A, %B ') + str(d.day) + d.strftime(', %Y')
    e['tick'] = d.strftime('%a %m.%d.%y'); e['label'] = f"Event {e['n']} of 05"
    e['meta'] = f"{e['long']} · {VENUE}"
    c = d - datetime.timedelta(days=6); b = d - datetime.timedelta(days=2)
    e['corr'] = c.strftime('%A, %B ') + str(c.day); e['brk'] = b.strftime('%A, %B ') + str(b.day)
    e['regtxt'] = 'Registration open' if e['reg'] == 'open' else 'Registration TBA'

def load(slug): return open(MD + slug + '.md', encoding='utf8').read()
def edit(md, pairs, name=''):
    for a, b in pairs:
        if a not in md: print('  !! edit not found in', name, ':', a[:60].replace('\n', ' '))
        md = md.replace(a, b, 1)
    return md
def esc(t): return html.escape(t, False)

SIDE = f'<div class="side-card"><span class="side-k">Need a hand?</span><p>Email the league and a staff member will get back to you.</p><a class="text-link" href="mailto:{MAIL}">{MAIL}</a></div>'
SIDE_REG = f'<div class="side-card"><span class="side-k">Ready to compete?</span><p>Registration for every event runs on Smoothcomp.</p><a class="text-link" href="{SC}" target="_blank" rel="noopener">Register {ARROW}</a></div>'

def doc(prose, toc=None, side=SIDE):
    t = ''
    if toc and len(toc) > 1:
        t = '<nav class="toc" aria-label="On this page"><span class="toc-h">On this page</span>' + ''.join(
            f'<a class="toc-a" data-jump href="#{i}"><span class="toc-n">{n:02d}</span><span>{x}</span></a>' for n, (i, x) in enumerate(toc, 1)) + '</nav>'
    return f'<div class="doc"><aside class="doc-side">{t}{side}</aside><article class="prose">{prose}</article></div>'

def sec(label, h2, body, note='', cls='', sid='', h2cls='h2-sm'):
    n = f'<p class="sec-note">{note}</p>' if note else ''
    i = f' id="{sid}"' if sid else ''
    return (f'<section class="sec sec-tight {cls}"{i}><div class="sec-head"><div><div class="label"><span class="eyebrow-rule" aria-hidden="true"></span><span>{label}</span></div>'
            f'<h2 class="h2 {h2cls}">{h2}</h2></div>{n}</div>{body}</section>')

def hcard(n, title, desc, slug, go='Open'):
    ext = slug.startswith('http')
    href = slug if ext else f'@@{slug}@@'
    tgt = ' target="_blank" rel="noopener"' if ext else ''
    return (f'<a class="hcard" href="{href}"{tgt}><span class="hcard-n">{n}</span><span class="hcard-t">{title}</span>'
            f'<p class="hcard-d">{desc}</p><span class="hcard-go"><span>{go}</span>{ARROW}</span></a>')

def cta(h='Step on the mat.', p='Registration for every AZBJJL event runs on Smoothcomp.', label='Register on Smoothcomp', href=SC):
    return (f'<section class="cta"><div><h2 class="cta-h">{h}</h2><p class="cta-p">{p}</p></div>'
            f'<a class="a-btn btn btn-ink" href="{href}" target="_blank" rel="noopener">{label} {ARROW}</a></section>')

# ---------------------------------------------------------------- weight tables (from the league's chart images)
MAXW = 'max'
GI = [('Rooster', 118.0, 127.0, 107.0, 98.0), ('Light feather', 129.0, 141.6, 118.0, 106.5), ('Feather', 141.6, 154.6, 129.0, 116.0),
      ('Light', 152.6, 168.0, 141.6, 152.6), ('Middle', 163.6, 181.6, 152.6, 163.6), ('Medium heavy', 175.0, 195.0, 163.6, 175.0),
      ('Heavy', 186.0, 208.0, 175.0, 186.0), ('Super heavy', 197.0, 222.0, MAXW, MAXW), ('Ultra heavy', MAXW, MAXW, None, None)]
NOGI = [('Rooster', 114.0, 122.6, 103.0, 94.0), ('Light feather', 125.0, 136.0, 114.0, 103.0), ('Feather', 136.0, 149.0, 125.0, 111.6),
        ('Light', 147.0, 162.6, 136.0, 120.6), ('Middle', 158.0, 175.6, 147.0, 129.0), ('Medium heavy', 169.0, 188.6, 158.0, 138.0),
        ('Heavy', 180.0, 202.0, 169.0, 147.0), ('Super heavy', 191.0, 215.0, MAXW, MAXW), ('Ultra heavy', MAXW, MAXW, None, None)]
KIDS_SEASON = '2027'   # roll the birth years below forward by one each season
KIDS = [('Kindergarten 1', '2022–2023', [36.0, 42.5, 49.0, 55.5, 62.0, 68.5, 75.0], None),
        ('Kindergarten 2', '2020–2021', [45.0, 51.5, 58.0, 64.5, 71.0, 77.5, 84.0], 84.0),
        ('Preteen 1', '2018–2019', [56.5, 63.0, 69.5, 76.0, 82.5, 89.0, 95.5], 95.5),
        ('Preteen 2', '2016–2017', [63.5, 70.0, 76.5, 83.0, 89.5, 96.0, 102.5, 109.0], 109.0),
        ('Jr teen', '2014–2015', [75.5, 83.0, 91.5, 100.0, 108.5, 117.0, 125.5, 134.0], 134.0),
        ('Teen', '2012–2013', [93.5, 102.0, 110.5, 119.0, 127.5, 136.0, 144.0, 153.0], 153.0)]

def wt_table(rows, label, cap):
    def c(v):
        if v is None: return '<td class="nil">—</td>'
        if v == MAXW: return '<td class="nil">No maximum</td>'
        return f'<td>{v:.1f}<i>lbs</i></td>'
    body = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(c(v) for v in r[1:]) + '</tr>' for r in rows)
    return (f'<div class="tbl-wrap" role="region" aria-label="{label}" tabindex="0"><table class="tbl"><thead><tr><th scope="col">Class</th><th scope="col">Juvenile male</th>'
            f'<th scope="col">Adult / Masters men</th><th scope="col">Adult / Masters female</th><th scope="col">Juvenile female</th></tr></thead><tbody>{body}</tbody></table></div>\n\n<p class="tbl-cap">{cap}</p>')

def kids_table():
    n = max(len(k[2]) + (1 if k[3] else 0) for k in KIDS)
    head = ''.join(f'<th scope="col">{k[0]}<small>Born {k[1]}</small></th>' for k in KIDS)
    body = ''
    for i in range(n):
        tds = ''
        for k in KIDS:
            if i < len(k[2]): tds += f'<td><i class="pre">Under</i>{k[2][i]:.1f}</td>'
            elif i == len(k[2]) and k[3]: tds += f'<td><i class="pre">Over</i>{k[3]:.1f}</td>'
            else: tds += '<td class="nil">—</td>'
        body += f'<tr>{tds}</tr>'
    return (f'<div class="tbl-wrap" role="region" aria-label="Kids weight classes" tabindex="0"><table class="tbl tbl-kids"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>\n\n'
            f'<p class="tbl-cap">Limits in pounds, weighed with the kimono on. Birth years are for the {KIDS_SEASON} season.</p>')

def fig(src, alt, cap): return f'<figure class="plate"><img src="assets/{src}" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
def vid(yt, label): return f'<a class="btn-ghost" href="https://youtu.be/{yt}" target="_blank" rel="noopener">{PLAY} {label}</a>'

# ---------------------------------------------------------------- carried-over document pages
def p_rules(L):
    md = edit(load('rules'), [
        ('## AZBJJL RULES\n\n', ''),
        ('[HERE](https://ibjjf.com/books-videos)', '[on the IBJJF site](https://ibjjf.com/books-videos).'),
        ('#### ATTENTION PARENTS:', '## Attention parents'),
        ('**IMPORTANT!!** The weigh in system', '!!! Weigh-in | The weigh in system'),
        ('## Weigh-In Policies and Procedures for the Kids Division (4-15 yrs):', '## Kids division weigh-in (ages 4–15)'),
        ('## TEAM POINTS:', '## Team points'),
        ('##### ATTENTION COACHES:', '## Attention coaches'),
        ('Schools with 1 competitor and 10 competitor – 2 coaches', '- Schools with 1 to 10 competitors: 2 coaches'),
        ('Schools between 11 and 20 competitors – 3 coaches', '- Schools with 11 to 20 competitors: 3 coaches'),
        ('Schools with over 20 competitors – 4 coaches', '- Schools with over 20 competitors: 4 coaches')], 'rules')
    h, toc = convert(md, L)
    return doc(h, toc)

def p_uniform(L):
    u = 'https://azbjjl.com/wp-content/uploads/'
    md = edit(load('uniform-weight-list'), [
        (f'## Athlete weight with kimono on.\n\n![]({u}2022/06/AZBJJL_weight_chart-01v2-1024x792.jpg)',
         '## Gi weight classes\n\n' + wt_table(GI, 'Gi weight classes', 'Limits in pounds. Athlete weight with kimono on.')),
        (f'## Kids weight classes (with kimono on):\n\n![]({u}2026/01/WhatsApp-Image-2026-01-16-at-16.52.43-1024x791.jpeg)', '## Kids weight classes\n\n' + kids_table()),
        ('###### UNIFORM REQUIREMENTS ARE BASED ON THE IBJJF RULES & REGULATIONS\n\n**What are the uniform requirements?**',
         '## Gi uniform requirements\n\nUniform requirements are based on the IBJJF rules and regulations.'),
        ('**Gi Material**', '### Gi material'),
        (f'![]({u}2021/11/azbjjl-20211028171753-768x593-1.jpg)\n\n', ''),
        ('## GI MEASUREMENTS', fig('doc_gi_patches.jpg', 'Diagram of the areas of the gi top and pants where patches are allowed', 'Where patches may be placed') + '\n\n## Gi measurements'),
        (f'![]({u}2021/11/azbjjl-20211028171633-768x593-1.jpg)', fig('doc_gi_measurements.jpg', 'Diagram of gi measurements: sleeve and pant length, collar width and belt', 'Gi measurements checked at inspection')),
        ('###### OTHER REQUIREMENTS', '### Other requirements'),
        (f'## NO-GI WEIGHT CLASSES\n\n![]({u}2021/11/nogi-weight-768x594-1.jpg)', '## No-Gi weight classes\n\n' + wt_table(NOGI, 'No-Gi weight classes', 'Limits in pounds.')),
        ('## NoGi Jiu Jitsu Uniform Requirements', '## No-Gi uniform requirements'),
        ('**KIDS DIVISIONS NO-GI UNIFORM REQUIREMENTS:**In an effort', '### Kids divisions\n\nIn an effort'),
        ('**KIDS SHIRTS AND RASH GUARDS:**Both genders', '**Kids shirts and rash guards:** Both genders'),
        ('JUVENILE AND ADULT MALE AND FEMALE Shirts and Rash Guards:', '### Juvenile and adult shirts and rash guards'),
        ('JUVENILE AND ADULT Shorts for men:', '### Juvenile and adult shorts for men'),
        ('JUVENILE AND ADULT Shorts, compression shorts and pants for women:', '### Juvenile and adult shorts, compression shorts and pants for women'),
        (f'![]({u}2025/04/NoGiUni.jpg)', fig('doc_nogi_uniform.jpg', 'Diagram of No-Gi uniform: shorts length between mid-thigh and knee', 'No-Gi shorts length'))], 'uniform')
    h, toc = convert(md, L)
    return doc(h, toc)

def p_faqs(L):
    md = load('faqs'); first = '**What are the next steps after registration closes?**'
    md = md[md.index(first, md.index(first) + 10):]
    parts = re.split(r'(?m)^\*\*([^*\n]+\?[^*\n]*)\*\*\s*$', md)
    items = ''
    for q, a in zip(parts[1::2], parts[2::2]):
        ah, _ = convert(a, L)
        items += f'<details class="faq-i"><summary class="faq-q"><span>{esc(q.strip())}</span><span class="faq-ic">{PLUS}</span></summary><div class="faq-a">{ah}</div></details>'
    n = len(parts[1::2])
    h = (f'<div data-faq><div class="faq-tools"><input class="faq-in" type="search" placeholder="Filter questions, for example: weigh-in" aria-label="Filter questions" data-faq-filter>'
         f'<span class="faq-count" data-faq-count>{n} questions</span></div><div class="faq">{items}</div></div>')
    return doc(h, None, SIDE + SIDE_REG)

def p_guidelines(L):
    h, toc = convert(edit(load('competitor-guidelines'), [('## COMPETITOR GUIDELINES\n\n', '')], 'guidelines'), L)
    return doc(h, toc)

def p_changes(L):
    md = edit(load('changes'), [
        ('**ALL CHANGES OR CANCELS MUST BE COMPLETED BEFORE THE CORRECTION DEADLINE.  THE CORRECTION DEADLINE IS ALWAYS THE SUNDAY BEFORE THE EVENT AND THE DATE IS POSTED ON THE EVENT PAGE.  NO CHANGES OR CANCELS AFTER THE DEADLINE HAS PASSED.**',
         '!!! Correction deadline | All changes or cancels must be completed before the correction deadline. The correction deadline is always the Sunday before the event and the date is posted on the event page. No changes or cancels after the deadline has passed.'),
        ('Competitors may need to change', '## Change your division\n\nCompetitors may need to change'),
        ('Kids and Juvenile compeitors may move up', '## Kids and juveniles moving up an age group\n\nKids and Juvenile compeitors may move up'),
        ('For both kids and adults if you are registered', '## Cancelling Gi or No-Gi only\n\nFor both kids and adults if you are registered'),
        ('If you need assistance please email', '## Need help\n\nIf you need assistance please email')], 'changes')
    h, toc = convert(md, L)
    return doc(h, toc, SIDE)

def p_scoring(L):
    tb = ('- Tie-Breaker\n\n- The academy with the greatest number of gold medals shall be declared the winner.b. In the event of a draw in the number of champions, the academy with the greatest number of silver medalists shall be declared the winner.'
          'c. In the event of a draw in the number of gold and silver medalists, the academy with the greatest number of highest-ranking champions shall be declared the winner.'
          'd. In the event of a draw in the number of highest-ranking champions, the academy with the highest-ranking and heaviest champion shall be declared the winner.'
          'e. In the event of a draw in all the aforementioned scenarios, the winner shall be determined at random.')
    tb2 = ('## Tie-breaker\n\n1. The academy with the greatest number of gold medals shall be declared the winner.\n\n2. In the event of a draw in the number of champions, the academy with the greatest number of silver medalists shall be declared the winner.\n\n'
           '3. In the event of a draw in the number of gold and silver medalists, the academy with the greatest number of highest-ranking champions shall be declared the winner.\n\n'
           '4. In the event of a draw in the number of highest-ranking champions, the academy with the highest-ranking and heaviest champion shall be declared the winner.\n\n'
           '5. In the event of a draw in all the aforementioned scenarios, the winner shall be determined at random.')
    md = edit(load('scoring'), [
        ('## TEAM AND ACADEMY SCORING\n\n', '## Two rankings\n\n'),
        ('ACADEMY RANKING: Points', '**Academy ranking:** Points'), ('TEAM RANKING: Points', '**Team ranking:** Points'),
        ('**NOTE:** *Athletes that train', '!!! Note | Athletes that train'), ('from all rankings.*', 'from all rankings.'),
        ('- Academies and Team/Affiliation will be recognized', '## Who scores for an academy\n\n- Academies and Team/Affiliation will be recognized'),
        ('- Points will be awarded to the top 8 athletes in a bracket as follows (These points count toward team/affiliation and academy points unless otherwise noted below.',
         '## Points per placement\n\nPoints are awarded to the top 8 athletes in a bracket as follows. These points count toward team/affiliation and academy points unless otherwise noted below.'),
        ('Points from divisions where only one athlete signed up', '## When points do not count\n\n- Points from divisions where only one athlete signed up'),
        (tb, tb2)], 'scoring')
    h, toc = convert(md, L)
    return doc(h, toc)

def p_coaches(L):
    tbl = ('<div class="tbl-wrap" role="region" aria-label="Coach wristbands by academy size" tabindex="0"><table class="tbl" style="min-width:520px"><thead><tr><th scope="col">Registered athletes</th><th scope="col">Coach</th><th scope="col">Assistant coach wristbands</th></tr></thead>'
           '<tbody><tr><th scope="row">0 to 4</th><td>1</td><td>0</td></tr><tr><th scope="row">5 to 10</th><td>1</td><td>1</td></tr><tr><th scope="row">11 to 20</th><td>1</td><td>2</td></tr><tr><th scope="row">Over 20</th><td>1</td><td>3</td></tr></tbody></table></div>')
    md = edit(load('coaches-id-program-details'), [
        ('## Coaches AREA Details\n\n', ''),
        ('O**nly coaches with wristband will be allowed in the competition area.**', '!!! Wristbands | Only coaches with a wristband will be allowed in the competition area.'),
        ('To accommodate assistant coaches', '## Wristbands by academy size\n\nTo accommodate assistant coaches'),
        ('0 to 4 registered athletes – One Coach +  0 assistant coach wristbands\n\n5 to 10 registered athletes – One Coach + 1 assistant coach wristband\n\n11 to 20 registered athletes – One Coach + 2 assistant coach wristbands\n\nOver 20 registered athletes – One Coach + 3 assistant coach wristbands', tbl),
        ('**There are separate coaches wristbands for the kids half of the day (gi and nogi combined) and adults (gi and nogi combined)**',
         'There are separate coaches wristbands for the kids half of the day (Gi and No-Gi combined) and adults (Gi and No-Gi combined).'),
        ('\n\nPenalties\n\n', '\n\n## Penalties\n\n'), ('sanctioned event sit', 'sanctioned events.')], 'coaches')
    bb = edit(load('black-belt-id'), [('## AZBJJL Black Belt ID Card Program', '## Black belt ID cards')], 'bbid')
    h, toc = convert(md + '\n\n' + bb, L)
    return doc(h, toc)

def p_academy_reg(L):
    h = (f'<p>The AZBJJL requires all academies to be registered with the federation in order for their athletes to be able to register for our events.</p>'
         f'<h2 id="how-to-register">How to register</h2><ol><li>The academy owner requests to be added as a valid academy through the Smoothcomp software.</li>'
         f'<li>Provide verification of a black belt instructor (see below).</li>'
         f'<li>After completing the application process, email <a href="mailto:{MAIL}">{MAIL}</a> and ask for the academy to be approved.</li></ol>'
         f'<a class="a-btn btn" href="{ACAD}" target="_blank" rel="noopener">Apply on Smoothcomp {ARROW}</a>'
         f'<h2 id="verification">Verification</h2><p>Academies must have a verified black belt instructor. Verification can be an IBJJF card or other proof of legitimate promotion.</p>'
         f'<p>Brown belt run academies must provide verification that they are affiliated with a verified black belt academy.</p>'
         f'<h2 id="after-approval">After approval</h2><p>Once the academy is approved, its athletes can register for events and its results count toward the season rankings. See <a href="@@scoring@@">team scoring</a> and <a href="@@ranking@@">rankings</a>.</p>')
    return doc(h, [('how-to-register', 'How to register'), ('verification', 'Verification'), ('after-approval', 'After approval')])

def p_staff(slug, L, pairs=()):
    h, toc = convert(edit(load(slug), list(pairs), slug), L, short_heads=True)
    return doc(h, None, SIDE)

def p_post(slug, L):
    md = load(slug)
    m = re.search(r'(?m)^- Post date .*$', md)
    if m: md = md[m.end():]
    md = re.split(r'(?m)^(#+ .*(Leave a Reply|Post navigation|Related).*|← .*|\[←.*)$', md)[0]
    md = re.sub(r'(?m)^(Categories|Tags|\.entry-[a-z-]+|\[Uncategorized\].*)$', '', md)
    md = re.sub(r'(?m)^(\[[←→].*|\.pagination.*|om </p>)$', '', md)
    h, _ = convert(md, L, images=IMG, short_heads=False)
    return h

# ---------------------------------------------------------------- new pages
def ruler_html(home_html):
    a = home_html.index('<div class="a-ruler ruler"'); b = home_html.index('<div class="events">', a)
    return home_html[a:b]

def erows(skip=None):
    r = ''
    for e in EVENTS:
        if skip and e['slug'] == skip: continue
        st = f"<b>{e['regtxt']}</b>" if e['reg'] == 'open' else e['regtxt']
        r += (f'<a class="erow" href="@@events/{e["slug"]}@@"><span class="erow-date">{e["card"]}</span><span class="erow-emb"><img src="assets/{e["emb"]}" alt="" loading="lazy"></span>'
              f'<span><span class="erow-name">{e["name"]}</span><span class="erow-meta">{e["n"]} / 05 · Saturday · Mesa, AZ · {st}</span></span><span class="ego">{ARROW}</span></a>')
    return f'<div class="erows">{r}</div>'

SESS = ('<div class="sess"><div class="sess-i"><span class="sess-k">Morning · from about 9am</span><h3 class="sess-t">Kids</h3>'
        '<p>White belts go first, youngest to oldest, followed by colored belts youngest to oldest. Kids divisions usually finish around 1pm.</p></div>'
        '<div class="sess-i"><span class="sess-k">Afternoon · to about 6pm</span><h3 class="sess-t">Juvenile &amp; adult</h3>'
        '<p>Juvenile blue belts start the session, then adult and masters divisions run youngest to oldest in this belt order: black, blue, purple, brown and white.</p></div></div>'
        '<p class="fine">The schedule varies from event to event. The final schedule and your mat are on the Smoothcomp event page once brackets are released.</p>')

def venue_block():
    return ('<div class="split"><div class="split-img"><img src="assets/venue_wide.jpg" alt="Competition mats and crowd inside the fieldhouse at Arizona Athletic Grounds" loading="lazy"></div>'
            '<div class="split-copy"><p>AZBJJL conducts its events at Arizona Athletic Grounds (formerly Legacy Park) in Mesa. We are in either Fieldhouse C or Fieldhouse A depending on the event.</p>'
            '<p>Check in at the front desk, then find your mat by the large numbered flags in each bullpen. We suggest arriving 90 minutes before your first match and being near the bullpen about 30 minutes before.</p>'
            '<p>Spectator tickets can be purchased at the door on event day or online ahead of the event. The online link goes out by email and social media when brackets are released.</p>'
            f'<a class="text-link" href="@@faqs@@">Event-day FAQs {ARROW}</a></div></div>')

KNOW = [('Rules', 'IBJJF ruleset, weigh-in policy, kids exhibition matches and team points.', 'rules'),
        ('Uniform &amp; weights', 'Gi and No-Gi weight classes for every age group, plus uniform requirements.', 'uniform-weight-list'),
        ('FAQs', 'Brackets, weigh-ins, schedules, spectator tickets and what happens if you miss weight.', 'faqs'),
        ('Registration changes', 'How to change division or cancel before the correction deadline.', 'changes')]
def know_cards(): return '<div class="hub hub-4">' + ''.join(hcard(f'{i:02d}', t, d, s, 'Read') for i, (t, d, s) in enumerate(KNOW, 1)) + '</div>'

def v_events(home_html):
    return (sec('2027 tournament schedule · 05 events', 'Five shots at gold.', ruler_html(home_html) + erows(),
                'Every event runs Gi and No-Gi divisions for kids and adults at every belt level, at Arizona Athletic Grounds in Mesa.', sid='schedule', h2cls='')
            + sec('Event day', 'How the day runs.', SESS, 'Events run roughly from 9am to 6pm. Kids compete in the morning, juveniles and adults in the afternoon.', 'sec-line sec-navy')
            + sec('The venue', 'Arizona Athletic Grounds.', venue_block(), '', 'sec-line')
            + sec('Before you register', 'Know it before you step on.', know_cards(), '', 'sec-line')
            + cta())

def v_event(e):
    opened = e['reg'] == 'open'
    kv = (f'<div class="kv"><div class="kv-i{" kv-i-on" if opened else ""}"><span class="kv-k">Registration</span><span class="kv-v">{"Open now" if opened else "To be announced"}</span>'
          f'<span class="kv-d">{"Register on Smoothcomp." if opened else "Opening date will be posted here and on Smoothcomp."}</span></div>'
          f'<div class="kv-i"><span class="kv-k">Correction deadline</span><span class="kv-v">{e["corr"]}</span><span class="kv-d">Always the Sunday before the event. Last day to change division or cancel for a refund.</span></div>'
          f'<div class="kv-i"><span class="kv-k">Brackets released</span><span class="kv-v">{e["brk"]}</span><span class="kv-d">Typically the Thursday before. Brackets and schedule appear on Smoothcomp.</span></div>'
          f'<div class="kv-i"><span class="kv-k">Event day</span><span class="kv-v">{e["d"].strftime("%A, %B ")}{e["d"].day}</span><span class="kv-d">Roughly 9am to 6pm at {VENUE}.</span></div></div>'
          '<p class="fine">Deadline and bracket dates follow league policy. The dates on the Smoothcomp event page are final.</p>')
    div = ('<div class="hub">'
           + hcard('Kids · ages 4–15', 'Kids', 'Gi and No-Gi. White, grey and yellow belts compete in separate divisions; orange and green belts compete together.', 'uniform-weight-list#kids-weight-classes', 'Kids weight classes')
           + hcard('Juvenile', 'Juvenile', 'Gi and No-Gi for juvenile male and female competitors.', 'uniform-weight-list#gi-weight-classes', 'Weight classes')
           + hcard('Adult · Masters', 'Adult &amp; masters', 'Gi and No-Gi at every belt, white through black. Open weight is available to colored belts who place in their division.', 'uniform-weight-list#gi-weight-classes', 'Weight classes') + '</div>')
    return (sec('Key dates', 'Mark these.', kv, '', sid='dates')
            + sec('Divisions', 'Every belt. Every age.', div, 'Gi and No-Gi divisions run at every AZBJJL event.', 'sec-line sec-navy')
            + sec('Event day', 'How the day runs.', SESS, '', 'sec-line')
            + sec('The venue', 'Arizona Athletic Grounds.', venue_block(), '', 'sec-line')
            + sec('Before you register', 'Know it before you step on.', know_cards(), '', 'sec-line')
            + sec('2027 season', 'The other four.', erows(skip=e['slug']), '', 'sec-line')
            + cta(h='See you on the mat.', p=f'{e["name"]} · {e["long"]} · {VENUE}.'))

def v_competitors():
    cards = [('Rules', 'IBJJF ruleset, weigh-in policy, kids exhibition matches and team points.', 'rules'),
             ('Uniform &amp; weights', 'Gi, kids and No-Gi weight classes, plus uniform requirements for each.', 'uniform-weight-list'),
             ('FAQs', 'The fifteen questions competitors and parents ask most.', 'faqs'),
             ('Competitor guidelines', 'Hygiene, check-in and what to do from arrival to the podium.', 'competitor-guidelines'),
             ('Registration changes', 'Change division or cancel before the correction deadline.', 'changes'),
             ('Pro division', 'Prize-money open weight format announced for the 2024 season.', 'pro')]
    steps = [('Arrive early', 'Be at the venue 90 minutes before your first match. Check in at the competitor table at the entrance.'),
             ('Check your weight', 'Use the test scale in the bullpen as often as you like, in your uniform. The official weigh-in has zero tolerance.'),
             ('Watch the screens', 'When your name appears in the upcoming matches, go to the gi checker and weigh-in table. You cannot check in early.'),
             ('Weigh in, then compete', 'You weigh in a few minutes before your first match. Your mat coordinator brings you to the mat; step on only when the referee says so.'),
             ('After the match', 'Wait for the referee to raise a hand and dismiss you. Winners return to the bullpen for the next match.'),
             ('Podium', 'Medal winners exit through the bullpen to the podium, in uniform. Adults sign up for open weight at the podium.')]
    return (sec('Competitor HQ', 'Everything in one place.', '<div class="hub">' + ''.join(hcard(f'{i:02d}', t, d, s, 'Read') for i, (t, d, s) in enumerate(cards, 1)) + '</div>')
            + sec('Event day', 'From the door to the podium.', '<div class="steps">' + ''.join(f'<div class="step"><h3 class="step-t">{t}</h3><p class="step-d">{d}</p></div>' for t, d in steps) + '</div>'
                  f'<p class="fine">Summary of the <a href="@@competitor-guidelines@@" style="color:var(--bone);text-decoration:underline">competitor guidelines</a> and <a href="@@faqs@@" style="color:var(--bone);text-decoration:underline">FAQs</a>. Those pages are the full word.</p>', '', 'sec-line sec-navy')
            + cta())

def v_academies():
    cards = [('Academy registration', 'Register your academy with the league so your athletes can sign up for events.', 'academy-registration'),
             ('Team scoring', 'How academy and team points are earned, when they do not count, and the tie-breaker.', 'scoring'),
             ('Rankings', 'Season standings for academies, associations and individual competitors.', 'ranking'),
             ('Coaches area', 'Coach and assistant coach wristbands by academy size, and conduct in the competition area.', 'coaches-id-program-details')]
    return (sec('For academies', 'Run your team’s season.', '<div class="hub hub-4">' + ''.join(hcard(f'{i:02d}', t, d, s, 'Read') for i, (t, d, s) in enumerate(cards, 1)) + '</div>')
            + cta(h='New to the league?', p='Academies apply through Smoothcomp, then email the league for approval.', label='Apply on Smoothcomp', href=ACAD))

def v_ranking():
    cards = (hcard('Academies', 'Kids academy', 'Season standings for kids teams by physical training location.', RANK, 'Smoothcomp')
             + hcard('Academies', 'Adult academy', 'Season standings for juvenile, adult and masters teams by academy.', RANK, 'Smoothcomp')
             + hcard('Associations', 'Kids &amp; adult association', 'Combined standings for affiliations made up of several academies.', RANK, 'Smoothcomp')
             + hcard('Individuals', 'Age, belt &amp; weight', 'Individual rankings for every division.', RANK, 'Smoothcomp'))
    intro = ('<div class="split"><div class="split-copy"><p>The AZBJJL has season rankings for Kids Academy, Adult Academy, and combined Kids &amp; Adult Association. There are also individual rankings based on age, belt and weight.</p>'
             '<p>You can view the up-to-date rankings after every tournament on Smoothcomp.</p>'
             f'<a class="a-btn btn" href="{RANK}" target="_blank" rel="noopener" style="align-self:flex-start">View rankings on Smoothcomp {ARROW}</a></div>'
             '<div class="split-img"><img src="assets/podium.jpg" alt="Medalists on the podium at an AZBJJL event" loading="lazy" style="object-position:50% 30%"></div></div>')
    return (sec('Season standings', 'Updated after every tournament.', intro)
            + sec('What is ranked', 'Four tables.', f'<div class="hub hub-4">{cards}</div>', '', 'sec-line sec-navy')
            + sec('How points work', 'Top eight score.', '<div class="prose"><ol class="pts pts-8">' + ''.join(
                f'<li><span class="pts-p">{p}</span><span class="pts-n">{n}<i>pts</i></span></li>' for p, n in [('1st', 90), ('2nd', 30), ('3rd', 10), ('4th', 10), ('5th', 5), ('6th', 5), ('7th', 5), ('8th', 5)])
                + f'</ol><a class="text-link" href="@@scoring@@">Full scoring rules {ARROW}</a></div>', '', 'sec-line'))

def v_about():
    h = ('<p>The Arizona Brazilian Jiu-Jitsu League’s mission is to promote and encourage the art of Brazilian Jiu-Jitsu in the State of Arizona, endorsing schools and instructors qualified to teach Brazilian Jiu-Jitsu.</p>'
         '<p>The AZBJJL follows most of the rules and regulations of the International Brazilian Jiu-Jitsu Federation, which is the sport’s highest authority. We are committed to promoting the best Brazilian Jiu-Jitsu tournaments in the Southwest.</p>'
         '<h2 id="since-2001">Since 2001</h2>'
         '<p>The 5th degree black belt and owner, Gustavo Dantas, has been promoting BJJ tournaments in Arizona without a break since 2001, becoming one of the most consistent tournament promoters in the world.</p>'
         '<p>Gustavo’s first event had forty competitors inside a school. He kept promoting until 2005, when the tournament broke 100 competitors for the first time. Today the league runs five events a year, with the biggest tournaments reaching 1,400 competitors.</p>'
         '<h2 id="why-we-do-it">Why we do it</h2>'
         '<p>We are committed to offering high quality BJJ events, helping practitioners, directly and indirectly, to achieve their personal goals and improve key life skills that can be developed through competition: discipline, work ethic, dealing with failure and success, getting out of your comfort zone, facing fears and anxieties, and performing under pressure.</p>'
         '<h2 id="jiu-jitsu-tribe">Jiu Jitsu Tribe</h2>'
         '<p>We also work in conjunction with Jiu Jitsu Tribe, a non-profit organization that aims to inspire positive change in the lives of impoverished communities through the study and implementation of Brazilian Jiu-Jitsu.</p>')
    stats = ('<div class="stats" style="max-width:640px">' + ''.join(f'<div class="a-stat stat"><span class="stat-n">{n}</span><span class="stat-t">{t}</span></div>' for n, t in [
        ('2001', 'Promoting jiu-jitsu tournaments in Arizona every year since.'), ('1,400', 'Competitors at the league’s largest events.'), ('05', 'Tournaments on the 2027 calendar.')]) + '</div>')
    return (doc(h, [('since-2001', 'Since 2001'), ('why-we-do-it', 'Why we do it'), ('jiu-jitsu-tribe', 'Jiu Jitsu Tribe')])
            + sec('By the numbers', 'Exclusively serving the<br>Arizona BJJ community<br><span class="or">for over 20 years.</span>', stats, '', 'sec-line sec-navy')
            + cta(h='Questions for the league?', p='Email us, or use the contact form.', label='Contact us', href='@@contact-us@@').replace(' target="_blank" rel="noopener"', ''))

def v_contact():
    h = (f'<p>For registration help, academy approvals and anything else, email the league. For division changes and cancellations, see <a href="@@changes@@">registration changes</a> first: most of them you can do yourself on Smoothcomp.</p>'
         f'<h2 id="email">Email</h2><p><a href="mailto:{MAIL}">{MAIL}</a></p>'
         '<h2 id="send-a-message">Send a message</h2>'
         f'<form class="cform" data-cform data-mailto="{MAIL}" data-endpoint="/contact.php" novalidate>'
         '<div class="hp" aria-hidden="true"><label for="cf-web">Leave this field empty</label><input id="cf-web" name="website" type="text" tabindex="-1" autocomplete="off"></div>'
         '<div class="fld"><label for="cf-name">Name</label><input id="cf-name" name="name" type="text" autocomplete="name" required></div>'
         '<div class="fld"><label for="cf-email">Email</label><input id="cf-email" name="email" type="email" autocomplete="email" required></div>'
         '<div class="fld"><label for="cf-topic">Topic</label><select id="cf-topic" name="topic"><option>Registration</option><option>Division change or cancel</option><option>Academy registration</option><option>Coaches</option><option>Sponsorship</option><option>Something else</option></select></div>'
         '<div class="fld"><label for="cf-msg">Message</label><textarea id="cf-msg" name="message" required></textarea></div>'
         f'<button class="a-btn btn" type="submit">Send message {ARROW}</button><p class="cform-note" data-cform-note role="status" aria-live="polite"></p></form>'
         '<h2 id="mail">Mail</h2><p>Mail correspondence only:</p><p>PO Box 6490<br>Chandler, AZ 85246<br>USA</p>'
         '<h2 id="social">Social</h2><p><a href="https://www.instagram.com/azbjjleague/" target="_blank" rel="noopener">Instagram @azbjjleague</a><br><a href="https://www.facebook.com/azbjjleague/" target="_blank" rel="noopener">Facebook</a></p>')
    return doc(h, [('email', 'Email'), ('send-a-message', 'Send a message'), ('mail', 'Mail'), ('social', 'Social')], SIDE_REG)

# ---------- 2027 community survey ----------
# The wording below is the survey. Values (the short words in each pair) are what gets recorded, so keep them
# stable once collecting has started. SURVEY_ENDPOINT stays empty until the league decides where answers go:
# with it empty the form sends nothing and only shows the thank-you screen.
SURVEY_CLOSES = 'January 24'
SURVEY_ENDPOINT = ''
# While True the page is a draft for review: it carries a notice that answers are not collected, stays out of the
# sitemap and asks search engines not to list it. Nothing on the site links to it either way until a link is added.
SURVEY_DRAFT = True
SV_ROLES = [('competitor', 'Competitor', 'I step on the mat.'), ('parent', 'Parent or guardian', 'My child competes.'),
            ('coach', 'Coach or academy owner', 'I bring a team.'), ('spectator', 'Spectator or supporter', 'I come to watch.')]
SV_RATE = [('registration', 'Registration on Smoothcomp'), ('info', 'Information before the event (schedule, brackets)'), ('checkin', 'Check-in and weigh-ins'),
           ('on_time', 'Running on schedule'), ('refereeing', 'Refereeing consistency'), ('awards', 'Medals and podium'),
           ('venue', 'Venue: parking, seating, food'), ('value', 'Value for the entry fee')]
SV_PRIORITIES = [('time_blocks', 'Published time blocks for every division', 'Know your window before you leave home.'),
                 ('kids_second_match', 'A guaranteed second match for kids', 'No child goes home after one match.'),
                 ('live_stream', 'Live stream of every mat', 'Family and teammates can watch from anywhere.'),
                 ('season_pass', 'Season pass or multi-event discount', 'Pay less when you commit to more events.'),
                 ('family_discount', 'Family discount for siblings', 'A lower fee for each additional child.'),
                 ('points_race', 'Season points race with year-end awards', 'Every event counts toward a 2027 title.'),
                 ('seating', 'Better seating and mat views', 'More room, closer to the action.'),
                 ('food_vendors', 'More food and vendor options', 'More choices on site through a long day.')]

def _sv_opts(name, items, kind='radio', cls='sv-opts'):
    return f'<div class="{cls}">' + ''.join(f'<label class="sv-opt"><input type="{kind}" name="{name}" value="{v}"><span>{esc(t)}</span></label>' for v, t in items) + '</div>'

def _sv_q(legend, body, hint='', attrs=''):
    h = f'<span class="sv-hint">{hint}</span>' if hint else ''
    return f'<fieldset class="sv-q"{attrs}><legend>{legend}{h}</legend>{body}</fieldset>'

def _sv_cards(name, items, kind, cls):
    return f'<div class="{cls}s">' + ''.join(f'<label class="sv-opt {cls}"><input type="{kind}" name="{name}" value="{v}"><span><strong>{esc(t)}</strong><small>{esc(x)}</small></span></label>' for v, t, x in items) + '</div>'

def v_survey():
    ynm = [('yes', 'Yes'), ('mostly', 'Mostly'), ('no', 'No')]
    you = ('<section class="sv-sec"><h2 id="about-you">About you</h2>'
           + _sv_q('Which best describes you?', _sv_cards('role', SV_ROLES, 'radio', 'sv-role'), 'Pick the one that fits best. It decides which questions you see.', ' data-sv-first')
           + _sv_q('Which age groups do you compete in, coach or follow?', _sv_opts('ages', [('kids_teens', 'Kids and teens'), ('juvenile', 'Juvenile'), ('adult', 'Adult'), ('masters', 'Masters')], 'checkbox'), 'Pick all that apply.')
           + _sv_q('Gi, No-Gi or both?', _sv_opts('style', [('gi', 'Gi'), ('nogi', 'No-Gi'), ('both', 'Both')]))
           + _sv_q('How many AZBJJL events did you attend in 2026?', _sv_opts('attended', [('none', 'None'), ('1', '1'), ('2_3', '2 or 3'), ('4_plus', '4 or more')]))
           + '</section>')
    away = ('<section class="sv-sec" data-sv-att="no"><h2 id="what-kept-you-away">What kept you away</h2>'
            + _sv_q('What kept you from our 2026 events?', _sv_opts('away', [('cost', 'Cost of entry'), ('dates', 'The dates did not work'), ('travel', 'Travel distance'), ('no_division', 'No opponents in my division'),
                                                                                ('other_events', 'Competed at other tournaments'), ('injury', 'Injury or time off'), ('new', 'New to jiu-jitsu'), ('other', 'Something else')], 'checkbox'), 'Pick all that apply.')
            + '</section>')
    nps = ('<div class="sv-nps">' + ''.join(f'<label class="sv-opt"><input type="radio" name="recommend" value="{n}"><span>{n}</span></label>' for n in range(11)) + '</div>'
           '<div class="sv-ends"><span>0 = not at all likely</span><span>10 = certain to</span></div>')
    rows = ''.join(f'<div class="sv-row" role="radiogroup" aria-labelledby="sv-r-{k}"><span class="sv-row-l" id="sv-r-{k}">{esc(t)}</span><div class="sv-scale">'
                   + ''.join(f'<label class="sv-opt"><input type="radio" name="rate_{k}" value="{n}" aria-label="{n}"><span>{n}</span></label>' for n in range(1, 6))
                   + f'<label class="sv-opt sv-na"><input type="radio" name="rate_{k}" value="na" aria-label="Not applicable"><span>N/A</span></label></div></div>' for k, t in SV_RATE)
    events = ('<section class="sv-sec" data-sv-att="yes"><h2 id="the-2026-events">The 2026 events</h2>'
              + _sv_q('How likely are you to recommend AZBJJL events to a teammate or another family?', nps)
              + _sv_q('Rate each part of event day.', '<div class="sv-key"><span>1 = poor</span><span>5 = excellent</span><span>N/A = did not use it</span></div><div class="sv-rows">' + rows + '</div>')
              + '</section>')
    comp = ('<section class="sv-sec" data-sv-role="competitor" data-sv-att="yes"><h2 id="for-competitors">For competitors</h2>'
            + _sv_q('Did you get enough matches?', _sv_opts('c_matches', ynm))
            + _sv_q('Did your divisions feel fairly matched?', _sv_opts('c_fair', ynm))
            + _sv_q('Would you enter any of these if we offered them?', _sv_opts('c_enter', [('absolute', 'Open-weight (absolute) divisions'), ('round_robin', 'Round-robin when a bracket is small'),
                                                                                              ('masters_brackets', 'More masters age brackets'), ('none', 'None of these')], 'checkbox'), 'Pick all that apply.')
            + '</section>')
    parent = ('<section class="sv-sec" data-sv-role="parent" data-sv-att="yes"><h2 id="for-parents">For parents</h2>'
              + _sv_q('How predictable was your child\'s match time?', _sv_opts('p_schedule', [('very', 'Very predictable'), ('somewhat', 'Somewhat'), ('not', 'Not predictable')]))
              + _sv_q('How well could you see your child\'s mat?', _sv_opts('p_view', [('clearly', 'Clearly'), ('partly', 'Partly'), ('hardly', 'Hardly at all')]))
              + _sv_q('How safe and well refereed did the kids\' matches feel?', _sv_opts('p_safety', [('very', 'Very'), ('mostly', 'Mostly'), ('not_enough', 'Not enough')]))
              + _sv_q('How many children do you register per event?', _sv_opts('p_children', [('1', '1'), ('2', '2'), ('3_plus', '3 or more')]))
              + '</section>')
    coach = ('<section class="sv-sec" data-sv-role="coach" data-sv-att="yes"><h2 id="for-coaches">For coaches and academy owners</h2>'
             + _sv_q('How many athletes do you usually bring to an event?', _sv_opts('k_athletes', [('1_10', '1 to 10'), ('11_20', '11 to 20'), ('over_20', 'More than 20')]))
             + _sv_q('The coach wristband allowance is:', _sv_opts('k_wristbands', [('too_few', 'Too few'), ('right', 'About right'), ('more', 'More than we need')]))
             + _sv_q('Brackets are released the Thursday before an event. That is:', _sv_opts('k_brackets', [('too_late', 'Too late'), ('right', 'About right'), ('early', 'Earlier than we need')]))
             + _sv_q('How often do you have athletes on several mats at the same time?', _sv_opts('k_mats', [('rarely', 'Rarely'), ('sometimes', 'Sometimes'), ('often', 'Often')]))
             + _sv_q('How much do team scoring and season rankings matter to your academy?', _sv_opts('k_rankings', [('a_lot', 'A lot'), ('somewhat', 'Somewhat'), ('not_much', 'Not much')]))
             + '</section>')
    spec = ('<section class="sv-sec" data-sv-role="spectator" data-sv-att="yes"><h2 id="for-spectators">For spectators</h2>'
            + _sv_q('How easy was it to know when and where your athlete was competing?', _sv_opts('s_finding', [('easy', 'Easy'), ('effort', 'It took some effort'), ('hard', 'Hard')]))
            + _sv_q('How was the view of the mats from the seating?', _sv_opts('s_view', [('good', 'Good'), ('ok', 'OK'), ('poor', 'Poor')]))
            + '</section>')
    pri = ('<section class="sv-sec"><h2 id="priorities">Priorities for 2027</h2>'
           + _sv_q('If we could only do three of these in 2027, which three?', _sv_cards('priority', SV_PRIORITIES, 'checkbox', 'sv-pri') + '<p class="sv-count" data-sv-count aria-live="polite">Pick up to three.</p>')
           + '</section>')
    last = ('<section class="sv-sec"><h2 id="last-word">Last word</h2>'
            '<div class="sv-q sv-text"><label for="sv-change">What one change would make you more likely to compete at, or bring your team to, more events in 2027?</label><textarea id="sv-change" name="one_change" maxlength="1500"></textarea></div>'
            '<div class="sv-q sv-text"><label for="sv-else">Anything else we should know?</label><textarea id="sv-else" name="anything_else" maxlength="1500"></textarea></div>'
            '<div class="sv-two"><div class="fld"><label for="sv-academy">Academy (optional)</label><input id="sv-academy" name="academy" type="text" maxlength="120" autocomplete="organization"></div>'
            '<div class="fld"><label for="sv-email">Email (optional)</label><input id="sv-email" name="email" type="email" maxlength="160" autocomplete="email"></div></div>'
            '</section>')
    form = (f'<form class="sv" data-survey data-endpoint="{SURVEY_ENDPOINT}" novalidate>'
            '<div class="hp" aria-hidden="true"><label for="sv-web">Leave this field empty</label><input id="sv-web" name="website" type="text" tabindex="-1" autocomplete="off"></div>'
            + you + away + events + comp + parent + coach + spec + pri + last +
            '<div class="sv-end"><p>Your answers are anonymous unless you add your email. We use them only to plan AZBJJL events.</p>'
            f'<button class="a-btn btn" type="submit">Send my answers {ARROW}</button><p class="cform-note" data-sv-note role="status" aria-live="polite"></p></div></form>'
            '<div class="sv-done" data-sv-done hidden tabindex="-1"><span class="note-k">Received</span><p class="sv-done-h">Thank you.</p>'
            '<p>Your answers go straight to the people who run the league, and they will help shape the 2027 season.</p>'
            '<p class="sv-unsent" data-sv-unsent hidden>This page is not collecting answers yet, so nothing was sent.</p>'
            f'<a class="text-link" href="@@events@@">See the 2027 events {ARROW}</a></div>')
    intro = ('<p>Every season we look for ways to make our events better for competitors, parents and coaches. Before 2027 starts, we want to hear from you.</p>'
             f'<p>The survey takes about three minutes. It is anonymous unless you choose to leave an email, and it is open through {SURVEY_CLOSES}.</p>')
    side = (f'<div class="side-card"><span class="side-k">2027 survey</span><p>About three minutes. Anonymous unless you leave an email. Open through {SURVEY_CLOSES}.</p></div>'
            f'<div class="side-card"><span class="side-k">Rather write to us?</span><p>Longer feedback is welcome by email.</p><a class="text-link" href="@@contact-us@@">Contact the league {ARROW}</a></div>')
    if SURVEY_DRAFT:
        intro += '<div class="note"><span class="note-k">Draft for review</span><p>This survey is not open yet. You can try every question, but answers are not being collected.</p></div>'
    return doc(intro + form, None, side)

POSTS = [('2022-az-open', '2022 AZ Open', 'February 24, 2022', 'post_azopen22.jpg'),
         ('2021-southwest-bjj-classic-results', '2021 Southwest BJJ Classic results', 'November 15, 2021', 'post_swc21.jpg'),
         ('how-do-you-stay-sharp-without-a-gym', 'How do you stay sharp without a gym?', 'November 15, 2021', 'post_sharp.jpg'),
         ('should-you-emulate-your-heroes', 'Should you emulate your heroes?', 'November 15, 2021', 'post_heroes.jpg'),
         ('is-jiu-jitsu-more-physical-or-more-mental', 'Is jiu-jitsu more physical or more mental?', 'November 15, 2021', 'post_mental.jpg')]

def v_blog(posts_html):
    cards = ''
    for slug, title, date, img in POSTS:
        text = re.sub(r'<[^>]+>', ' ', re.sub(r'<figure.*?</figure>', '', posts_html[slug], flags=re.S))
        text = re.sub(r'\s+', ' ', text).strip()
        x = text[:150].rsplit(' ', 1)[0] + '…'
        cards += (f'<a class="ncard" href="@@{slug}@@"><span class="ncard-img"><img src="assets/{img}" alt="" loading="lazy"></span><span class="ncard-b"><span class="ncard-k">{date}</span>'
                  f'<span class="ncard-t">{title}</span><p class="ncard-x">{esc(x)}</p></span></a>')
    return sec('From the league', 'Results, recaps and reads.', f'<div class="news">{cards}</div>')
