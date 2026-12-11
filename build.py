#!/usr/bin/env python3
"""Builds the AZBJJL site.
  dist/     the real multi-page static site (folder per page, old WordPress addresses kept)
  preview/  the same pages as one hash-routed file, for viewing inside a Claude artifact
Run: python3 -I build.py"""
import os, re, sys, json, shutil, html, datetime, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C
from content import EVENTS, SC, ARROW, MAIL, sec, doc, cta, hcard
from md import convert
from PIL import Image

S = os.path.dirname(os.path.abspath(__file__)) + '/'
BASE = 'https://azbjjl.com/'
VER = '0'
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,500;0,600;0,700;1,700;1,800;1,900&amp;family=Barlow:wght@400;500;600&amp;family=DM+Mono:wght@400;500&amp;display=swap">')
MENU_IC = '<svg aria-hidden="true" fill="none" height="16" stroke="currentColor" stroke-width="2.2" viewBox="0 0 20 16" width="20"><path d="M1 2h18M1 8h18M1 14h18"></path></svg>'
X_IC = '<svg aria-hidden="true" fill="none" height="20" stroke="currentColor" stroke-width="2.2" viewBox="0 0 20 20" width="20"><path d="M4 4l12 12M16 4L4 16"></path></svg>'

NAV = [
    ('Events', 'events', 'events', [('2027', 'Full schedule', 'events')] + [(e['card'], e['name'], 'events/' + e['slug']) for e in EVENTS]),
    ('Competitors', 'competitors', 'competitors', [('01', 'Rules', 'rules'), ('02', 'Uniform &amp; weights', 'uniform-weight-list'), ('03', 'FAQs', 'faqs'),
                                                   ('04', 'Competitor guidelines', 'competitor-guidelines'), ('05', 'Registration changes', 'changes')]),
    ('Academies', 'academies', 'academies', [('01', 'Academy registration', 'academy-registration'), ('02', 'Team scoring', 'scoring'), ('03', 'Rankings', 'ranking')]),
    ('Rankings', 'ranking', 'ranking', []),
    ('Coaches', 'coaches-id-program-details', 'coaches', []),
    ('About', 'about-us', 'about', []),
    ('Contact', 'contact-us', 'contact', []),
]

def nav(cur):
    items = ''
    for label, slug, key, subs in NAV:
        here = ' is-here' if key == cur else ''
        menu = ''
        if subs: menu = '<div class="nav-menu">' + ''.join(f'<a class="nav-sub" href="@@{s}@@"><span class="nav-sub-k">{k}</span><span>{t}</span></a>' for k, t, s in subs) + '</div>'
        items += f'<div class="nav-item"><a class="a-nav-link nav-link{here}" href="@@{slug}@@"{" aria-current=\"true\"" if here else ""}>{label}</a>{menu}</div>'
    return (f'<nav aria-label="Primary" class="a-navtab nav nav-tab"><div class="a-navlinks navlinks">{items}</div><div class="nav-right">'
            f'<a class="a-btn btn btn-sm" href="{SC}" target="_blank" rel="noopener">Register</a>'
            f'<button class="menu-btn" type="button" data-menu-open aria-haspopup="dialog">{MENU_IC}<span>Menu</span></button></div></nav>')

def mobile_menu():
    g = ''
    for label, slug, key, subs in NAV:
        s = ''.join(f'<a class="mm-a" href="@@{x}@@">{t}</a>' for k, t, x in subs)
        g += f'<div class="mm-g"><a class="mm-h" href="@@{slug}@@">{label}</a>' + (f'<div class="mm-subs">{s}</div>' if s else '') + '</div>'
    return (f'<div class="mm" id="mm" hidden role="dialog" aria-modal="true" aria-label="Menu"><div class="mm-top"><span class="mm-k">Menu</span>'
            f'<button class="mm-x" type="button" data-menu-close aria-label="Close menu">{X_IC}</button></div><nav aria-label="All pages">{g}</nav>'
            f'<a class="a-btn btn" href="{SC}" target="_blank" rel="noopener">Register on Smoothcomp {ARROW}</a></div>')

def chrome_top():
    e = EVENTS[0]
    return ('<a class="skip" data-jump href="#main">Skip to content</a>'
            '<a aria-label="AZBJJL home" class="a-tab tab" href="@@@@"><img alt="" class="tab-emb" src="assets/emblem_navy.png"><img alt="AZBJJL, Arizona Brazilian Jiu-Jitsu League" class="tab-word" src="assets/wordmark_navy.png"></a>'
            '<div class="a-ticktab tick tick-tab"><div class="a-tickl tick-l"><span aria-hidden="true" class="a-dot tick-dot"></span><span>Next up</span><span aria-hidden="true" class="tick-sep">/</span>'
            f'<span data-next="name">{e["name"]}</span><span aria-hidden="true" class="tick-sep">/</span><span data-next="tick">{e["tick"]}</span><span aria-hidden="true" class="tick-sep">/</span><span>Mesa, AZ</span></div>'
            '<div class="tick-r"><span data-days>—</span> <span data-days-l>days out</span></div></div>')

def footer():
    cols = [('Season', [('2027 events', 'events'), ('Rankings', 'ranking'), ('Register on Smoothcomp', SC)]),
            ('Compete', [('Rules', 'rules'), ('Uniform &amp; weights', 'uniform-weight-list'), ('FAQs', 'faqs'), ('Competitor guidelines', 'competitor-guidelines'), ('Registration changes', 'changes')]),
            ('Academies', [('Academy registration', 'academy-registration'), ('Team scoring', 'scoring'), ('Coaches area', 'coaches-id-program-details')]),
            ('League', [('About', 'about-us'), ('Contact', 'contact-us'), ('Event staff', 'training'), ('Instagram', 'https://www.instagram.com/azbjjleague/'), ('Facebook', 'https://www.facebook.com/azbjjleague/')])]
    c = ''
    for h, links in cols:
        c += f'<div class="foot-col"><span class="foot-h">{h}</span>' + ''.join(
            (f'<a class="foot-a" href="{s}" target="_blank" rel="noopener">{t}</a>' if s.startswith('http') else f'<a class="foot-a" href="@@{s}@@">{t}</a>') for t, s in links) + '</div>'
    return ('<footer class="foot"><div class="foot-top"><div class="foot-brand"><img alt="AZBJJL" class="foot-logo" src="assets/logo_white.png">'
            '<p class="foot-p">Arizona Brazilian Jiu-Jitsu League. Gi and No-Gi tournaments for every belt and every age.</p>'
            f'<a class="foot-a" href="mailto:{MAIL}">{MAIL}</a></div>{c}</div>'
            '<div class="foot-bot"><span>© 2027 AZBJJL. All rights reserved.</span><span>Mesa, Arizona</span></div></footer>')

LB = ('<div class="lb" hidden id="lb"><div aria-label="Video player" aria-modal="true" class="lb-in" role="dialog">'
      f'<button aria-label="Close video" class="lb-x" id="lbx" type="button">{X_IC}</button><video class="lb-vid" controls id="lbv" playsinline></video></div></div>')

def phero(p):
    crumbs = ' <span class="crumb-sep" aria-hidden="true">/</span> '.join((f'<a href="@@{s}@@">{l}</a>' if s is not None else f'<span>{l}</span>') for l, s in p['crumbs'])
    pos = f' style="object-position:{p["pos"]}"' if p.get('pos') else ''
    img = f'<img class="phero-img" src="assets/{p["img"]}" alt=""{pos}>' if p.get('img') else ''
    emb = f'<div class="phero-emb"><img src="assets/{p["emb"]}" alt="{p["title"]} emblem"></div>' if p.get('emb') else ''
    lede = f'<p class="phero-lede">{p["lede"]}</p>' if p.get('lede') else ''
    return (f'<header class="phero"><div class="phero-bg" aria-hidden="true">{img}<div class="phero-shade"></div><div class="a-stripes stripes pstripes"></div></div>{nav(p["nav"])}'
            f'<div class="phero-body"><div class="phero-main"><div class="eyebrow"><span aria-hidden="true" class="eyebrow-rule"></span><span>{crumbs}</span></div>'
            f'<h1 class="h1 ph1 {p.get("h1cls", "")}">{p["h1"]}</h1>{lede}{p.get("meta", "")}{p.get("acts", "")}</div>{emb}</div></header>')

def home_view():
    h = open(S + 'src/home.html', encoding='utf8').read()
    h = h.replace('{{nav}}', nav('home'))
    it = iter(EVENTS)
    h = re.sub(r'(<a class="a-ecard[^"]*"[^>]*?)href="[^"]*"', lambda m: m.group(1) + f'href="@@events/{next(it)["slug"]}@@"', h)
    h = h.replace('Reg. opens [DATE]', 'Registration TBA')
    anchors = iter(['gi-weight-classes', 'no-gi-weight-classes', 'kids-weight-classes', 'no-gi-weight-classes'])
    h = re.sub(r'(<a class="a-card card"[^>]*?)href="#s-hq"', lambda m: m.group(1) + f'href="@@uniform-weight-list#{next(anchors)}@@"', h)
    h = h.replace('<a class="text-link" href="#s-league">', '<a class="text-link" href="@@about-us@@">')
    links = {'Rules': 'rules', 'Uniform &amp; weight list': 'uniform-weight-list', 'Competitor guidelines': 'competitor-guidelines', 'FAQs': 'faqs', 'Registration changes': 'changes',
             'Academy registration': 'academy-registration', 'Team scoring': 'scoring', 'Rankings': 'ranking', 'Coaches zone': 'coaches-id-program-details', 'Contact the league': 'contact-us'}
    def hq(m):
        t = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if t not in links: print('  !! home link not mapped:', t); return m.group(0)
        return f'<a class="a-link link" href="@@{links[t]}@@">{m.group(2)}</a>'
    h = re.sub(r'<a class="a-link link" href="#s-hq">(\s*)(.*?)</a>', lambda m: hq(m), h, flags=re.S)
    h = h.replace('<span class="next-label">', '<span class="next-label" data-next="heroLabel">').replace('<span class="next-name">', '<span class="next-name" data-next="name">').replace('<span class="next-meta">', '<span class="next-meta" data-next="meta">')
    h = re.sub(r'<a ([^>]*?)href="(https://azbjjf\.smoothcomp[^"]*)"', lambda m: f'<a {m.group(1)}href="{m.group(2)}" target="_blank" rel="noopener"' if 'target=' not in m.group(0) else m.group(0), h)
    h = h.replace('href="#s-', 'data-jump href="#s-')
    a = h.index('</header>') + 9
    return h[:a] + '<main id="main">' + h[a:] + '</main>', open(S + 'src/home.html', encoding='utf8').read()

def crumbs(*c): return [('AZBJJL', '')] + list(c)

def make_pages(home_raw):
    L = {s: s for s in ['rules', 'faqs', 'changes', 'scoring', 'ranking', 'coordinator3', 'scorekeeper', 'gi-check', 'training', 'uniform-weight-list', 'competitor-guidelines',
                         'academy-registration', 'contact-us', 'about-us', 'pro']}
    L['coaches-id-program-details'] = 'coaches-id-program-details'
    P = []
    def add(slug, title, h1, lede, view, navk, cr, **k):
        P.append(dict(slug=slug, title=title, h1=h1, lede=lede, view=view, nav=navk, crumbs=cr, **k))
    comp = ('Competitors', 'competitors'); acad = ('Academies', 'academies'); evs = ('Events', 'events'); abt = ('About', 'about-us'); stf = ('Event staff', 'training')
    add('events', '2027 events', 'The 2027 season.', 'Five tournaments at Arizona Athletic Grounds in Mesa. Gi and No-Gi, all belts and all ages.', C.v_events(home_raw), 'events', crumbs(('Events', None)), img='table_flags.jpg')
    for e in EVENTS:
        opened = e['reg'] == 'open'
        acts = ('<div class="phero-acts">' + (f'<a class="a-btn btn" href="{SC}" target="_blank" rel="noopener">Register on Smoothcomp {ARROW}</a>' if opened else '<a class="a-btn-ghost btn-ghost" data-jump href="#dates">Key dates</a>')
                + f'<span class="phero-meta"><span data-days="{e["date"]}">—</span> <span data-days-l>days out</span></span></div>')
        add('events/' + e['slug'], e['name'], e['name'] + '.', '', C.v_event(e), 'events', crumbs(evs, (e['label'], None)), img=e['img'], emb=e['emb'], h1cls='ph1-sm',
            meta=f'<p class="phero-lede">{e["long"]} · {C.VENUE}</p>', acts=acts, desc=f'{e["name"]}: {e["long"]} at {C.VENUE}. Gi and No-Gi, all belts and all ages.')
    add('competitors', 'Competitors', 'Competitor HQ.', 'Rules, weights, uniform and event-day guidance. Read it before you step on.', C.v_competitors(), 'competitors', crumbs(('Competitors', None)), img='adult_gi_dark.jpg')
    add('rules', 'Rules', 'Rules.', 'The AZBJJL follows the IBJJF ruleset, with league policies for weigh-ins, kids divisions and team points.', C.p_rules(L) + cta(), 'competitors', crumbs(comp, ('Rules', None)), img='venue_mat.jpg')
    add('uniform-weight-list', 'Uniform & weight list', 'Uniform &amp; weights.', 'Weight classes for Gi, kids and No-Gi divisions, and the uniform each one requires.', C.p_uniform(L) + cta(), 'competitors', crumbs(comp, ('Uniform &amp; weights', None)), img='adult_gi_blackbelt.jpg')
    add('faqs', 'FAQs', 'FAQs.', 'Answers to the questions competitors and parents ask most.', C.p_faqs(L) + cta(), 'competitors', crumbs(comp, ('FAQs', None)), img='crowd_flags.jpg')
    add('competitor-guidelines', 'Competitor guidelines', 'Competitor guidelines.', 'What to expect from the moment you arrive to the moment you leave the podium.', C.p_guidelines(L) + cta(), 'competitors', crumbs(comp, ('Guidelines', None)), img='kids_gi_handshake.jpg', h1cls='ph1-sm')
    add('changes', 'Registration changes or cancels', 'Registration changes.', 'Change your division or cancel your registration before the correction deadline.', C.p_changes(L) + cta(), 'competitors', crumbs(comp, ('Registration changes', None)), img='adult_nogi_a.jpg', h1cls='ph1-sm')
    pro_md = C.edit(C.load('pro'), [('# AZBJJL PRO DIVISION OFFERING PRIZE MONEY FOR OPEN WEIGHT DIVISIONS AT THREE 2024 EVENTS', '!!! 2024 season | This page describes the Pro Division format as announced for the 2024 season.')], 'pro').replace('\n\nOPEN CLASSES\n\n', '\n\n**OPEN CLASSES**\n\n')
    ph, pt = convert(pro_md, L, images=C.IMG)
    add('pro', 'Pro division', 'Pro division.', 'Prize money for adult black belt open weight divisions, as announced for the 2024 season.', doc(ph, pt) + cta(), 'competitors', crumbs(comp, ('Pro division', None)), img='adult_closeup.jpg')
    add('academies', 'Academies', 'Academies.', 'Register your academy, follow the season standings and bring your coaches mat-side.', C.v_academies(), 'academies', crumbs(('Academies', None)), img='kids_gi_hug.jpg')
    add('academy-registration', 'Academy registration', 'Academy registration.', 'Academies register with the league before their athletes can sign up for events.', C.p_academy_reg(L), 'academies', crumbs(acad, ('Registration', None)), img='girls_gi.jpg', h1cls='ph1-sm')
    add('scoring', 'Team and academy scoring', 'Team scoring.', 'How academies and teams earn points across the season.', C.p_scoring(L), 'academies', crumbs(acad, ('Scoring', None)), img='kids_gi_jump.jpg')
    add('ranking', 'Rankings', 'Rankings.', 'Season standings for academies, associations and individual competitors.', C.v_ranking(), 'ranking', crumbs(('Rankings', None)), img='podium.jpg', pos='50% 22%')
    add('coaches-id-program-details', 'Coaches area', 'Coaches area.', 'Who can coach mat-side, how many wristbands each academy receives, and what is expected.', C.p_coaches(L), 'coaches', crumbs(('Coaches', None)), img='coach_back.jpg')
    add('about-us', 'About the league', 'About the league.', 'Promoting Brazilian Jiu-Jitsu tournaments in Arizona, without a break, since 2001.', C.v_about(), 'about', crumbs(('About', None)), img='women_gi.jpg', h1cls='ph1-sm')
    add('contact-us', 'Contact', 'Contact.', 'The fastest way to reach the league is email.', C.v_contact(), 'contact', crumbs(('Contact', None)), img='adult_nogi_winner.jpg')
    add('survey', '2027 community survey', 'Shape the 2027 season.', 'Coaches, parents and competitors: tell us what to keep, what to fix and what to add. It takes about three minutes.',
        C.v_survey(), 'survey', crumbs(('2027 survey', None)), img='kids_gi_hug.jpg', unlisted=C.SURVEY_DRAFT)
    pod, _ = convert(C.edit(C.load('podcast'), [('## PODCAST\n\n', '')], 'podcast'), L)
    add('podcast', 'Podcast', 'Podcast.', 'The AZ Brazilian Jiu Jitsu League podcast.', doc(pod, None), 'about', crumbs(abt, ('Podcast', None)))
    staff_cards = '<div class="hub">' + hcard('Role 01', 'Mat coordinator', 'Calling athletes, staging matches and keeping one match on the mat with one on deck.', 'coordinator3', 'Training') \
        + hcard('Role 02', 'Scorekeeper', 'Referee hand gestures, the Smoothcomp scoreboard and table equipment.', 'scorekeeper', 'Training') \
        + hcard('Role 03', 'Gi checker', 'Uniform inspection before the weigh-in, and what to do about an illegal gi.', 'gi-check', 'Training') + '</div>' \
        + '<p class="fine">Weigh-in table and floater roles are briefed on site.</p>'
    add('training', 'Event staff training', 'Event staff.', 'Training for the people who keep AZBJJL events running on schedule.', sec('Staff training', 'Pick your role.', staff_cards), '', crumbs(('Event staff', None)), img='kids_nogi_faceoff.jpg')
    add('coordinator3', 'Mat coordinator training', 'Mat coordinator.', '', C.p_staff('coordinator3', L), '', crumbs(stf, ('Mat coordinator', None)), h1cls='ph1-sm')
    add('scorekeeper', 'Scorekeeper training', 'Scorekeeper.', '', C.p_staff('scorekeeper', L, [
        ('**Smoothcomp Scoreboard Operation**', C.vid('1iJWvTMAr3Y', 'Watch: referee hand gestures') + '\n\n**Smoothcomp Scoreboard Operation**'),
        ('The following video demonstrates the operation of the Smoothcomp scoreboard.', 'The following video demonstrates the operation of the Smoothcomp scoreboard.\n\n' + C.vid('3T1C6QJKo80', 'Watch: Smoothcomp scoreboard'))]), '', crumbs(stf, ('Scorekeeper', None)), h1cls='ph1-sm')
    add('gi-check', 'Gi checker training', 'Gi checker.', '', C.p_staff('gi-check', L, [
        ('Please review the training video for important information about the role.', 'Please review the training video for important information about the role.\n\n' + C.vid('4OENYMWZ7jk', 'Watch the training video'))]), '', crumbs(stf, ('Gi checker', None)), h1cls='ph1-sm')
    add('map', 'Venue map', 'Venue map.', '', doc(C.fig('venue_map.jpg', 'Floor plan of the fieldhouse showing registration, check-in table, t-shirt booth and mats', 'Fieldhouse layout'), None), 'events', crumbs(evs, ('Venue map', None)), h1cls='ph1-sm')
    add('parking', 'Parking', 'Parking.', '', doc(C.fig('venue_parking.jpg', 'How to pay for parking at the venue in three steps', 'Paying for parking'), None), 'events', crumbs(evs, ('Parking', None)), h1cls='ph1-sm')
    nf = ('<div class="nf"><p class="phero-lede">That page is not here. It may have moved when the site was rebuilt.</p><div class="phero-acts">'
          f'<a class="a-btn btn" href="@@@@">Back to home {ARROW}</a><a class="a-btn-ghost btn-ghost" href="@@events@@">2027 events</a><a class="a-btn-ghost btn-ghost" href="@@competitors@@">Competitor HQ</a></div></div>')
    add('404', 'Page not found', 'Off the mat.', '', nf, '', crumbs(('404', None)))
    return P

REDIRECTS = {'assistant-coaches-program': 'coaches-id-program-details', 'black-belt-id': 'coaches-id-program-details', 'coordinator2': 'coordinator3', 'coord': 'coordinator3',
             'elementor-1007': 'coaches-id-program-details', 'lovato-seminar': '', 'rollin-through-the-valley-gracie-arizona': '',
             # the news section was removed in the redesign: its old addresses go to the homepage
             'blog': '', **{s: '' for s, *_ in C.POSTS}}

def htaccess():
    """Apache rules for SiteGround: not-found page, permanent redirects for retired addresses, caching."""
    red = ''.join(f'RedirectMatch 301 ^/{re.escape(o)}/?$ /{n + "/" if n else ""}\n' for o, n in REDIRECTS.items())
    return f"""# AZBJJL static site. Generated by build.py (htaccess): change it there, not here.
# Installed as public_html/.htaccess by the publisher, only when a server-file update has been allowed.
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html

# Always use the secure address, and one name for the site (azbjjl.com, without www)
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{{HTTPS}} off
  RewriteCond %{{HTTP:X-Forwarded-Proto}} !https
  RewriteRule ^ https://%{{HTTP_HOST}}%{{REQUEST_URI}} [L,R=301]
  RewriteCond %{{HTTP_HOST}} ^www\\.azbjjl\\.com$ [NC]
  RewriteRule ^ https://azbjjl.com%{{REQUEST_URI}} [L,R=301]
</IfModule>

# Pages that were merged or retired in the 2027 redesign
{red}
# WordPress addresses that no longer exist
RedirectMatch 301 ^/index\\.php$ /
RedirectMatch 301 ^/(feed|comments/feed)/?$ /
RedirectMatch 301 ^/(category|tag|author)/.*$ /
RedirectMatch 404 ^/(wp-login\\.php|xmlrpc\\.php|wp-admin(/.*)?|wp-json(/.*)?)$

<IfModule mod_headers.c>
  # Pages: "private" keeps SiteGround's server cache from holding a copy and "no-cache" makes browsers
  # re-check, so an edit shows the moment it is published. Every stylesheet, script, photo and video
  # address carries a fingerprint of its contents (?v=...), so those can be kept for a long time.
  Header set Cache-Control "private, no-cache"
  <FilesMatch "\\.(css|js)$">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </FilesMatch>
  <FilesMatch "\\.(jpe?g|png|webp|mp4)$">
    Header set Cache-Control "public, max-age=2592000"
  </FilesMatch>
  Header set X-Content-Type-Options "nosniff"
  Header set Referrer-Policy "strict-origin-when-cross-origin"
</IfModule>

AddType video/mp4 .mp4
AddType image/webp .webp
"""

def route(slug): return slug.replace('/', '-') or 'home'

def resolve(t, cur, spa):
    depth = 0 if not cur else cur.count('/') + 1
    rel = '/' if cur == '404' else '../' * depth
    def rep(m):
        slug, _, frag = m.group(1).partition('#')
        if spa: return '#' + route(slug) + (f'" data-then="{frag}' if frag else '')
        path = rel + (slug + '/' if slug else '')
        return (path or './') + ('#' + frag if frag else '')
    t = re.sub(r'@@([^@"<>]*)@@', rep, t)
    if not spa and rel: t = re.sub(r'(src|poster|href|data-open)="(assets|media)/', rf'\1="{rel}\2/', t)
    return t, rel

def head(title, desc, canon, rel, spa=False, noindex=False):
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{html.escape(title, False)}</title>\n'
            + ('<meta name="robots" content="noindex">\n' if noindex else '')
            + f'<meta name="description" content="{html.escape(desc, True)}">\n' + (f'<link rel="canonical" href="{canon}">\n' if canon else '')
            + f'<meta property="og:title" content="{html.escape(title, True)}">\n<meta property="og:description" content="{html.escape(desc, True)}">\n<meta property="og:type" content="website">\n'
            + (f'<meta property="og:url" content="{canon}">\n<meta property="og:image" content="{BASE}assets/og.jpg">\n' if canon else '')
            + f'<meta name="theme-color" content="#04090F">\n<link rel="icon" href="{rel}assets/favicon.png">\n{FONTS}\n<link rel="stylesheet" href="{rel}assets/site.css?v={VER}">\n</head>\n')

_HASH = {}
def stamp(doc_):
    """Give every local image and video address a short fingerprint of the file's contents, so a replaced
    file is fetched fresh by returning visitors while unchanged files stay cached."""
    def rep(m):
        f = S + 'dist/' + m.group(3)
        if f not in _HASH:
            _HASH[f] = hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8] if os.path.isfile(f) else ''
        return m.group(0)[:-1] + ('?v=' + _HASH[f] if _HASH[f] else '') + '"'
    return re.sub(r'((?:src|poster|href|data-open)=")((?:\.\./)*|/)((?:assets|media)/[^"?#]+)"', rep, doc_)

def title_of(p): return 'AZBJJL | Arizona Brazilian Jiu-Jitsu League' if p['slug'] == '' else f"{p['title']} | AZBJJL"

def main():
    home, home_raw = home_view()
    pages = [dict(slug='', title='Home', view=home, desc="Arizona's premier Jiu-Jitsu tournaments since 2001. Five events in 2027 at Arizona Athletic Grounds, Mesa. Gi and No-Gi, all belts and all ages.")]
    for p in make_pages(home_raw):
        p['view'] = phero(p) + '<main id="main">' + p['view'] + '</main>'
        p.setdefault('desc', re.sub(r'<[^>]+>', '', p.get('lede') or p['title']))
        pages.append(p)
    css = open(S + 'src/base.css', encoding='utf8').read() + '\n' + open(S + 'src/site.css', encoding='utf8').read()
    evjs = [dict(date=e['date'], name=e['name'].replace('‑', '-'), tick=e['tick'], meta=e['meta'], n=e['n'],
                 heroLabel=('Season opener · 01 of 05' if e['n'] == '01' else f"Next event · {e['n']} of 05")) for e in EVENTS]
    js = 'window.AZ_EVENTS=' + json.dumps(evjs, ensure_ascii=False) + ';\n' + open(S + 'src/site.js', encoding='utf8').read()
    global VER
    VER = hashlib.sha1((css + js).encode('utf8')).hexdigest()[:10]   # changes whenever the stylesheet or script changes, so browsers fetch the new one
    top, foot, mm = chrome_top(), footer(), mobile_menu()
    for out in ('dist', 'preview'):
        shutil.rmtree(S + out, ignore_errors=True)
        shutil.copytree(S + 'static/assets', S + out + '/assets'); shutil.copytree(S + 'static/media', S + out + '/media')
        open(S + out + '/assets/site.css', 'w', encoding='utf8').write(css); open(S + out + '/assets/site.js', 'w', encoding='utf8').write(js)
        im = Image.open(S + 'static/assets/emblem_navy.png').convert('RGBA'); bg = Image.new('RGBA', (192, 192), (243, 239, 232, 255))
        im.thumbnail((150, 150)); bg.paste(im, ((192 - im.width) // 2, (192 - im.height) // 2), im); bg.convert('RGB').save(S + out + '/assets/favicon.png')
    og = Image.open(S + 'static/assets/venue_wide.jpg').convert('RGB'); w, h = og.size; th = int(w * 630 / 1200)
    og.crop((0, max(0, (h - th) // 2), w, max(0, (h - th) // 2) + th)).resize((1200, 630)).save(S + 'dist/assets/og.jpg', quality=84)

    # ---- dist: one folder per page
    for p in pages:
        body = f'<body>\n<div class="a-root root" id="s-top">{top}{p["view"]}{foot}</div>{mm}{LB}\n'
        t, rel = resolve(body, p['slug'], False)
        canon = BASE + (p['slug'] + '/' if p['slug'] else '')
        doc_ = head(title_of(p), p['desc'], None if p['slug'] == '404' else canon, rel, noindex=bool(p.get('unlisted'))) + t + f'<script src="{rel}assets/site.js?v={VER}" defer></script>\n</body>\n</html>\n'
        path = S + 'dist/' + ('404.html' if p['slug'] == '404' else (p['slug'] + '/' if p['slug'] else '') + 'index.html')
        os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf8').write(stamp(doc_))
    for old, new in REDIRECTS.items():
        os.makedirs(S + 'dist/' + old, exist_ok=True); to = '../' + (new + '/' if new else '')
        open(S + f'dist/{old}/index.html', 'w', encoding='utf8').write(
            f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved | AZBJJL</title><meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="{BASE}{new + "/" if new else ""}"><meta name="robots" content="noindex"></head><body><p>This page has moved. <a href="{to}">Continue</a>.</p></body></html>')
    real = [p for p in pages if p['slug'] != '404' and not p.get('unlisted')]
    today = datetime.date.today().isoformat()
    open(S + 'dist/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'<url><loc>{BASE}{p["slug"] + "/" if p["slug"] else ""}</loc><lastmod>{today}</lastmod></url>\n' for p in real) + '</urlset>\n')
    open(S + 'dist/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
    # Files that run on the server travel in the build as plain text under _server/. The publisher never copies that
    # folder to the public site; it installs these three only when an update has been allowed on SiteGround.
    os.makedirs(S + 'dist/_server', exist_ok=True)
    open(S + 'dist/_server/htaccess.txt', 'w').write(htaccess())
    shutil.copy(S + 'server/contact.php', S + 'dist/_server/contact.php.txt')
    shutil.copy(S + 'server/publish.php', S + 'dist/_server/publish.php.txt')

    # ---- preview: every page in one file, hash-routed
    tpl = ''
    for p in pages:
        v, _ = resolve(p['view'], p['slug'], True)
        tpl += f'<template data-route="{route(p["slug"])}" data-title="{html.escape(title_of(p), True)}">{v}</template>\n'
    shell, _ = resolve(f'<body data-spa>\n<div class="a-root root" id="s-top">{top}<div id="view"></div>{foot}</div>{mm}{LB}\n', '', True)
    open(S + 'preview/index.html', 'w', encoding='utf8').write(
        head('AZBJJL 2027 Website Preview', pages[0]['desc'], None, '') + shell + tpl + f'<script src="assets/site.js?v={VER}"></script>\n</body>\n</html>\n')
    print('pages', len(pages), '| dist files', sum(len(f) for _, _, f in os.walk(S + 'dist')), '| preview index', os.path.getsize(S + 'preview/index.html') // 1024, 'KB')
    return pages

if __name__ == '__main__':
    main()
