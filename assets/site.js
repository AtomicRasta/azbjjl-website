window.AZ_EVENTS=[{"date": "2027-03-06", "name": "Arizona International Open", "tick": "Sat 03.06.27", "meta": "Saturday, March 6, 2027 · Arizona Athletic Grounds, Mesa", "n": "01", "heroLabel": "Season opener · 01 of 05"}, {"date": "2027-05-15", "name": "Grand Canyon Spring Invitational", "tick": "Sat 05.15.27", "meta": "Saturday, May 15, 2027 · Arizona Athletic Grounds, Mesa", "n": "02", "heroLabel": "Next event · 02 of 05"}, {"date": "2027-07-10", "name": "Arizona State Jiu-Jitsu Championship", "tick": "Sat 07.10.27", "meta": "Saturday, July 10, 2027 · Arizona Athletic Grounds, Mesa", "n": "03", "heroLabel": "Next event · 03 of 05"}, {"date": "2027-10-16", "name": "Southwest Classic", "tick": "Sat 10.16.27", "meta": "Saturday, October 16, 2027 · Arizona Athletic Grounds, Mesa", "n": "04", "heroLabel": "Next event · 04 of 05"}, {"date": "2027-12-04", "name": "Grand Canyon Fall Invitational", "tick": "Sat 12.04.27", "meta": "Saturday, December 4, 2027 · Arizona Athletic Grounds, Mesa", "n": "05", "heroLabel": "Next event · 05 of 05"}];
/* AZBJJL site script. One file for every page.
   window.AZ_EVENTS is written by the build from data in build.py.
   When <body data-spa> is present (the single-file preview), pages live in <template data-route> and are
   switched in script; on the real multi-page site that part is skipped. */
(function(){
  'use strict';
  var mm = window.matchMedia ? window.matchMedia.bind(window) : function(){ return {matches:false}; };
  var reduce = mm('(prefers-reduced-motion: reduce)').matches;
  var noHover = mm('(hover: none)').matches;
  var SPA = document.body.hasAttribute('data-spa');
  var EVENTS = window.AZ_EVENTS || [];
  var smooth = reduce ? 'auto' : 'smooth';

  /* ---------- dates: ticker, countdowns, "next up" ---------- */
  function day0(d){ d.setHours(0,0,0,0); return d; }
  function parse(iso){ var p = iso.split('-'); return new Date(+p[0], +p[1]-1, +p[2]); }
  function daysTo(iso){ return Math.round((parse(iso).getTime() - day0(new Date()).getTime()) / 86400000); }
  function nextEvent(){ for(var i=0;i<EVENTS.length;i++){ if(daysTo(EVENTS[i].date) >= 0) return EVENTS[i]; } return null; }
  function fillDates(root){
    var ne = nextEvent();
    root.querySelectorAll('[data-days]').forEach(function(n){
      var iso = n.getAttribute('data-days') || (ne && ne.date); if(!iso) return;
      var d = daysTo(iso), lab = n.parentNode.querySelector('[data-days-l]');
      if(d > 0){ n.textContent = String(d); if(lab) lab.textContent = d === 1 ? 'day out' : 'days out'; }
      else if(d === 0){ n.textContent = 'Today'; if(lab) lab.textContent = ''; }
      else { n.textContent = 'Complete'; if(lab) lab.textContent = ''; }
    });
    root.querySelectorAll('[data-next]').forEach(function(n){
      var k = n.getAttribute('data-next');
      if(ne && ne[k] != null) n.textContent = ne[k];
      else if(!ne && k === 'name') n.textContent = '2027 season complete';
    });
  }

  /* ---------- video: hero loop, in-view clips, hover clips ---------- */
  var waiting = [], observers = [];
  function play(v){ if(!v) return; var p; try{ p = v.play(); }catch(e){} if(p && p.catch){ p.catch(function(){ if(waiting.indexOf(v) < 0) waiting.push(v); }); } }
  function stop(v){ try{ v.pause(); }catch(e){} }
  function retry(){ var w = waiting.slice(); waiting = []; w.forEach(function(v){ if(v.dataset.want === '1' && v.isConnected) play(v); }); }
  ['pointerdown','keydown','touchstart'].forEach(function(t){ window.addEventListener(t, retry, {passive:true}); });
  function watch(list, threshold){
    if(!list.length || !('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function(es){ es.forEach(function(e){ var v = e.target; if(e.isIntersecting){ v.dataset.want = '1'; play(v); } else { v.dataset.want = '0'; stop(v); } }); }, {threshold: threshold});
    list.forEach(function(v){ io.observe(v); }); observers.push(io);
  }
  function initVideo(root){
    var q = function(s){ return Array.prototype.slice.call(root.querySelectorAll(s)); };
    if(!reduce){
      q('video[data-auto]').forEach(function(v){ v.dataset.want = '1'; play(v); });
      watch(q('video[data-auto]'), .05);
      watch(q('video[data-inview]'), .35);
      if(noHover) watch(q('video[data-hover]'), .6);
    }
    q('video[data-hover]').forEach(function(v){
      var card = v.closest('a');
      v.addEventListener('playing', function(){ v.classList.add('is-on'); });
      v.addEventListener('pause', function(){ v.classList.remove('is-on'); });
      if(!card || noHover) return;
      function on(){ v.dataset.want = '1'; play(v); }
      function off(){ v.dataset.want = '0'; stop(v); try{ v.currentTime = 0; }catch(e){} }
      card.addEventListener('mouseenter', on); card.addEventListener('mouseleave', off);
      card.addEventListener('focus', on); card.addEventListener('blur', off);
    });
  }
  function teardown(){ observers.forEach(function(o){ o.disconnect(); }); observers = []; waiting = []; }

  /* ---------- video player (lightbox) ---------- */
  var lb = document.getElementById('lb'), lbv = document.getElementById('lbv'), lbx = document.getElementById('lbx'), lastBtn = null;
  function lbKey(e){ if(e.key === 'Escape') closeLb(); }
  function openLb(btn){
    if(!lb) return;
    lastBtn = btn; lbv.src = btn.getAttribute('data-open');
    var sound = btn.getAttribute('data-sound') === '1';
    lbv.muted = !sound; lbv.loop = !sound; lbv.controls = true;
    lb.hidden = false; document.addEventListener('keydown', lbKey); lbx.focus();
    var p; try{ p = lbv.play(); }catch(e){} if(p && p.catch) p.catch(function(){});
  }
  function closeLb(){
    try{ lbv.pause(); }catch(e){} lbv.removeAttribute('src'); try{ lbv.load(); }catch(e){}
    lb.hidden = true; document.removeEventListener('keydown', lbKey); if(lastBtn && lastBtn.isConnected) lastBtn.focus();
  }
  if(lb){ lbx.addEventListener('click', closeLb); lb.addEventListener('click', function(e){ if(e.target === lb) closeLb(); }); }

  /* ---------- menu (small screens) ---------- */
  var menu = document.getElementById('mm'), menuOpener = null;
  function menuKey(e){ if(e.key === 'Escape') closeMenu(); }
  function openMenu(btn){ if(!menu) return; menuOpener = btn; menu.hidden = false; document.documentElement.classList.add('mm-open'); document.addEventListener('keydown', menuKey); var x = menu.querySelector('[data-menu-close]'); if(x) x.focus(); }
  function closeMenu(){ if(!menu || menu.hidden) return; menu.hidden = true; document.documentElement.classList.remove('mm-open'); document.removeEventListener('keydown', menuKey); if(menuOpener && menuOpener.isConnected) menuOpener.focus(); }

  /* ---------- in-page jumps (never change the address) ---------- */
  function jump(id, instant){
    var t = document.getElementById(id); if(!t) return false;
    if(id === 's-top') window.scrollTo({top: 0, behavior: instant ? 'instant' : smooth});
    else t.scrollIntoView({behavior: instant ? 'instant' : smooth, block: 'start'});
    return true;
  }
  document.addEventListener('click', function(e){
    var t = e.target; if(!t || !t.closest) return;
    var op = t.closest('[data-open]'); if(op){ e.preventDefault(); openLb(op); return; }
    var mo = t.closest('[data-menu-open]'); if(mo){ openMenu(mo); return; }
    if(t.closest('[data-menu-close]')){ closeMenu(); return; }
    var a = t.closest('a'); if(!a) return;
    if(menu && menu.contains(a)) closeMenu();
    if(a.hasAttribute('data-jump')){ e.preventDefault(); jump((a.getAttribute('href') || '').replace(/^.*#/, '')); return; }
    if(SPA){
      var href = a.getAttribute('href') || '';
      if(href.charAt(0) !== '#') return;
      e.preventDefault();
      var th = a.getAttribute('data-then'), r = href.slice(1) || 'home';
      if(r === current){ if(!(th && jump(th))) window.scrollTo({top: 0, behavior: smooth}); return; }
      go(r, th, true);
    }
  });

  /* ---------- FAQ filter ---------- */
  document.addEventListener('input', function(e){
    var inp = e.target; if(!inp.matches || !inp.matches('[data-faq-filter]')) return;
    var q = inp.value.trim().toLowerCase(), wrap = inp.closest('[data-faq]') || document, n = 0;
    wrap.querySelectorAll('.faq-i').forEach(function(d){ var hit = !q || d.textContent.toLowerCase().indexOf(q) >= 0; d.hidden = !hit; if(hit) n++; });
    var c = wrap.querySelector('[data-faq-count]'); if(c) c.textContent = n + (n === 1 ? ' question' : ' questions');
  });

  /* ---------- contact form ----------
     With data-endpoint set (a form service URL) the message is posted there.
     Without it the visitor's own email app is opened with the message filled in. */
  document.addEventListener('submit', function(e){
    var f = e.target; if(!f.matches || !f.matches('[data-cform]')) return;
    e.preventDefault();
    var note = f.querySelector('[data-cform-note]'), to = f.getAttribute('data-mailto'), ep = f.getAttribute('data-endpoint');
    var v = function(n){ var el = f.elements[n]; return el ? String(el.value).trim() : ''; };
    function say(t){ if(note) note.textContent = t; }
    if(!v('name') || !v('message') || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email'))){ say('Please add your name, a valid email address and a message.'); return; }
    if(ep){
      say('Sending…');
      fetch(ep, {method:'POST', headers:{'Content-Type':'application/json','Accept':'application/json'}, body: JSON.stringify({name:v('name'), email:v('email'), topic:v('topic'), message:v('message'), website:v('website')})})
        .then(function(r){ if(!r.ok) throw new Error('bad status'); f.reset(); say('Thanks. Your message was sent; we will reply by email.'); })
        .catch(function(){ say('That did not go through. Please email ' + to + ' directly.'); });
      return;
    }
    var subject = 'AZBJJL website: ' + (v('topic') || 'Question');
    var body = v('message') + '\n\n' + v('name') + '\n' + v('email');
    try{ window.location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body); }catch(err){}
    say('Your email app should open with this message ready to send. If nothing opens, write to ' + to + '.');
  });

  /* ---------- community survey ----------
     One form, several paths. The role picked first decides which role questions show, and someone who attended
     no 2026 event gets "what kept you away" in place of the event ratings. Questions that are not shown are
     disabled, so they are never sent. With no data-endpoint nothing is sent: the form only shows its thank-you. */
  function svVal(f, n){ var c = f.querySelector('input[name="' + n + '"]:checked'); return c ? c.value : ''; }
  function svSync(f){
    var role = svVal(f, 'role'), none = svVal(f, 'attended') === 'none';
    f.querySelectorAll('[data-sv-role],[data-sv-att]').forEach(function(el){
      var r = el.getAttribute('data-sv-role'), a = el.getAttribute('data-sv-att');
      var on = (!r || r === role) && (!a || (a === 'no') === none);
      el.hidden = !on;
      el.querySelectorAll('input,textarea,select').forEach(function(i){ i.disabled = !on; });
    });
    var n = f.querySelectorAll('input[name="priority"]:checked').length;
    f.querySelectorAll('input[name="priority"]').forEach(function(b){ b.disabled = n >= 3 && !b.checked; });
    var c = f.querySelector('[data-sv-count]');
    if(c) c.textContent = n === 0 ? 'Pick up to three.' : n + ' of 3 picked.' + (n >= 3 ? ' Unpick one to swap.' : '');
    var note = f.querySelector('[data-sv-note]'); if(note && role) note.textContent = '';
  }
  document.addEventListener('change', function(e){ var f = e.target.closest ? e.target.closest('[data-survey]') : null; if(f) svSync(f); });
  document.addEventListener('submit', function(e){
    var f = e.target; if(!f.matches || !f.matches('[data-survey]')) return;
    e.preventDefault();
    var note = f.querySelector('[data-sv-note]');
    function say(t){ if(note) note.textContent = t; }
    if(!svVal(f, 'role')){
      say('Pick the role that fits you best at the top, so we can ask the right questions.');
      var first = f.querySelector('[data-sv-first]'); if(first) first.scrollIntoView({block:'center'});
      return;
    }
    var data = {};
    new FormData(f).forEach(function(v, k){
      v = String(v).trim(); if(v === '') return;
      if(k in data){ if(!Array.isArray(data[k])) data[k] = [data[k]]; data[k].push(v); } else { data[k] = v; }
    });
    function done(sent){
      var d = f.parentNode.querySelector('[data-sv-done]'); if(!d){ say('Thank you. Your answers were received.'); return; }
      var u = d.querySelector('[data-sv-unsent]'); if(u) u.hidden = sent;
      f.hidden = true; d.hidden = false; d.focus({preventScroll:true}); d.scrollIntoView({block:'center'});
    }
    var ep = f.getAttribute('data-endpoint');
    if(!ep){ done(false); return; }
    say('Sending…');
    fetch(ep, {method:'POST', headers:{'Content-Type':'application/json','Accept':'application/json'}, body: JSON.stringify(data)})
      .then(function(r){ if(!r.ok) throw new Error('bad status'); done(true); })
      .catch(function(){ say('That did not go through. Please try again in a moment.'); });
  });

  /* ---------- per-page setup ---------- */
  function init(root){ fillDates(root); initVideo(root); root.querySelectorAll('[data-survey]').forEach(svSync); }

  if(!SPA){ init(document); return; }

  /* ---------- single-file preview ----------
     Pages are switched here in script and the address never changes, so the artifact's link always opens
     on the homepage whichever page it was copied from. Back and Forward work through history state. */
  var view = document.getElementById('view'), tpls = {}, current = null;
  document.querySelectorAll('template[data-route]').forEach(function(t){ tpls[t.getAttribute('data-route')] = t; });
  try{ history.scrollRestoration = 'manual'; }catch(e){}
  function render(r, th){
    var t = tpls[r] || tpls['404']; current = tpls[r] ? r : '404';
    closeMenu(); if(lb && !lb.hidden) closeLb(); teardown();
    view.textContent = ''; view.appendChild(t.content.cloneNode(true));
    document.title = t.getAttribute('data-title') || document.title;
    fillDates(document); initVideo(view);
    if(!(th && jump(th, true))) window.scrollTo({top: 0, left: 0, behavior: 'instant'});
  }
  function go(r, th, push){ if(push){ try{ history.pushState({r: r}, ''); }catch(e){} } render(r, th); }
  function dropHash(){ if(location.hash){ try{ history.replaceState(history.state, '', location.pathname + location.search); }catch(e){} } }
  window.addEventListener('popstate', function(e){ render((e.state && e.state.r) || 'home'); });
  window.addEventListener('hashchange', dropHash);
  dropHash();
  try{ history.replaceState({r: 'home'}, ''); }catch(e){}
  render('home');
})();
