#!/usr/bin/env python3
"""Work pages: grid of every piece + a full-screen feed (tap a card, swipe up
for the next one, like reels). Used on /work/social/ and /work/advertising/.

Idempotent: rewrites the blocks between <!--REELS--> markers and updates the
counts in the category chips. Run from the repo root:  python3 reels.py
"""
import json, re, pathlib, html, subprocess

ROOT = pathlib.Path(__file__).resolve().parent

# slug, video, poster, title, label (format), client / line
SOCIAL = [
    ("elagua", "films/elagua.mp4", "media/elagua.jpg", "El agua", "Short film", "A summer afternoon, told vertically."),
    ("joker", "films/joker.mp4", "media/s_joker.jpg", "Joker vs. Gangster", "Trend · COLORS", "The same stairs, a different colour every cut."),
    ("tobogan", "films/s_tobogan.mp4", "media/s_tobogan.jpg", "Slide over Barcelona", "POV · Phonk", "Jump off a rooftop and land in the pool."),
    ("teslaep1", "films/s_teslaep1.mp4", "media/s_teslaep1.jpg", "Tesla explains · Ep. 1", "AI character · Aether Labs", "Nikola Tesla on wireless light, in 20 seconds."),
    ("tuex", "films/s_tuex.mp4", "media/s_tuex.jpg", "Your ex", "Comic · Artiverse", "The dossier that turned into a ghost."),
    ("lasal", "films/s_lasal.mp4", "media/s_lasal.jpg", "Does salt boil faster?", "Explainer · @aprendiendocosas.ai", "A kitchen myth, settled in a minute."),
    ("richy", "films/s_richy.mp4", "media/s_richy.jpg", "Richy's friends · Ep. 1", "Series · Animals", "A parking space with a view."),
    ("luisma", "films/s_luisma.mp4", "media/s_luisma.jpg", "Micro naranja", "Trend", "The orange-wall trend, our way."),
    ("sebusca", "films/s_sebusca.mp4", "media/s_sebusca.jpg", "Wanted: a fed-up company", "Ad · 1975 · Aether Labs", "A manager from 1975 who has typed it five times."),
    ("auraknows", "films/s_auraknows.mp4", "media/s_auraknows.jpg", "Aura knows everything", "Launch · Aura Studio", "Cold open, real office, one product."),
    ("maquetitis", "films/s_maquetitis.mp4", "media/s_maquetitis.jpg", "Demo-itis", "Cartoon · Dani Boada", "When you love the demo more than the record."),
    ("aetherson", "films/s_aetherson.mp4", "media/s_aetherson.jpg", "Dr. Aetherson dances", "Motion transfer · Aether Labs", "Our AI influencer takes the street."),
    ("jomo", "films/s_jomo.mp4", "media/s_jomo.jpg", "JOMO", "Music campaign · Paule", "The glass on the cover fills with the wave."),
    ("barba", "films/s_barba.mp4", "media/s_barba.jpg", "15 seconds", "Cartoon · Artiverse", "Day 93, 94, 95… still waiting for the venue."),
    ("respuesta", "films/s_respuesta.mp4", "media/s_respuesta.jpg", "Reply to the AI reel", "Reply · Aether Labs", "Somebody said it; we answered in 70s style."),
    ("auralogo", "films/s_auralogo.mp4", "media/s_auralogo.jpg", "Our logo, according to AI", "Launch · Aura Studio", "No AI redraws your logo. Aura pastes it."),
    ("flaco", "films/s_flaco.mp4", "media/s_flaco.jpg", "El flaco favor", "Talking head + cartoon · Dani Boada", "Thirty cuts, checked word by word."),
    ("monito", "films/s_monito.mp4", "media/s_monito.jpg", "Monito Día · Mollet", "UGC · Monito Día", "Empanadas, a street and a lot of charm."),
]

ADVERTISING = [
    ("duet", "films/duet_yes_v36.mp4", "media/duet_yes.jpg", "Claude Duet", "The Spot · Anthropic (unofficial spec)", "The office that learned to say yes."),
    ("roadster", "films/tesla_tele.mp4", "media/tesla_tele.jpg", "The Roadster, 1977", "The Spot · Tesla (unofficial spec)", "A car that didn't exist yet, sold on 70s television."),
    ("ultimahora", "films/a_ultimahora.mp4", "media/a_ultimahora.jpg", "Breaking news", "The Spot · Aether Labs", "The news bulletin that announces your AI partner."),
    ("conquien", "films/conquien.mp4", "media/conquien.jpg", "Who do you talk to about your ideas?", "The campaign of ideas · 01", "Aether Labs, on the people who listen."),
    ("maquina", "films/a_maquina.mp4", "media/a_maquina.jpg", "The idea machine", "The campaign of ideas · 02", "An idea, made real before it was finished."),
    ("saturnino", "films/a_saturnino.mp4", "media/a_saturnino.jpg", "Saturnino draws the method", "The campaign of ideas · 03", "The method, drawn by hand."),
    ("especialistas", "films/a_especialistas.mp4", "media/a_especialistas.jpg", "You're all AI specialists now", "The Spot · Aether Labs", "A course, the diplomas and the people who took it."),
    ("encarna", "films/encarna.mp4", "media/encarna.jpg", "Encarna", "The Spot · Aether Labs", "The receptionist who picks up every call."),
    ("robin", "films/robin.mp4", "media/robin.jpg", "Robin", "The Spot · Aether Labs", "Robin reads your website so you don't have to."),
    ("aether1977", "films/aether1977.mp4", "media/aether1977.jpg", "Aether, 1977", "Brand film · Aether Labs", "The studio, as if it had opened in 1977."),
    ("aipartner", "films/aipartner.mp4", "media/aipartner.jpg", "AI Partner", "The Spot · Aether Labs", "Someone in charge of your AI, every single day."),
    ("auraopus", "films/higgsopus.mp4", "media/higgsopus.jpg", "Aura × Opus", "The Spot · Aura Studio", "Our answer to Higgsfield: Aura, driven by Claude Opus."),
    ("kmeleon", "films/kmeleon.mp4", "media/kmeleon.jpg", "The signature", "The Spot · Kmeleon", "One signature. The whole story in a single cut."),
    ("munchs", "films/munchs_v8.mp4", "media/munchs_v8.jpg", "Munch's ASMR", "The Spot · Food", "Close enough to hear it."),
    ("casalumen", "films/casalumen.mp4", "media/casalumen.jpg", "Casa Lumen", "Brand film · Architecture", "A house told through its light."),
    ("espana", "films/espana_luz.mp4", "media/espana_luz.jpg", "Spain, in light", "Brand film", "A country seen from above, one light at a time."),
    ("sabana", "films/artiv_sabana.mp4", "media/artiv_sabana.jpg", "The savannah", "Artiverse · Side B", "A manager hunts a gig; the theatre runs away."),
    ("western", "films/artiv_western.mp4", "media/artiv_western.jpg", "The western", "Artiverse · Side B", "Wanted: a band. Won by drawing Artiverse."),
]

# page, list, chip label, card aspect, heading caps
PAGES = [
    ("work/social/index.html", SOCIAL, "social", "Social", "9/16", "All social"),
    ("work/advertising/index.html", ADVERTISING, "advertising", "Advertising", "4/5", "All advertising"),
]
# banners that now play the latest cut
BANNER_SWAP = {"maquina_v4": "a_maquina", "cartoon50": "a_saturnino"}


def aspect(path):
    try:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=s=x:p=0", str(ROOT / path)], capture_output=True, text=True).stdout.strip()
        w, h = map(int, o.split("x")[:2])
        return round(w / h, 4)
    except Exception:
        return 0.5625

PLAY = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 0l9 5-9 5z" fill="currentColor"/></svg>'

CSS = r"""<style>/*REELSCSS*/
#all-reels{background:var(--paper);padding:clamp(3.5rem,8vw,6.5rem) clamp(1.25rem,6vw,5rem);position:relative;z-index:2}
.rs-head{max-width:1320px;margin:0 auto 2.2rem}
.rs-head .caps{margin:0 0 .8rem;color:#5b1322}
.rs-head h3{font-family:var(--serif);font-weight:400;font-size:clamp(2rem,3.8vw,3.3rem);line-height:1.05;color:#5b1322;margin:0}
.rs-head h3 em{color:var(--rose)}
.rs-grid{max-width:1320px;margin:auto;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:clamp(.7rem,1.4vw,1.2rem)}
.rs-card{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;color:#5b1322;min-width:0}
.rs-card:focus-visible .rs-img{outline:3px solid var(--rose);outline-offset:3px}
.rs-img{position:relative;display:block;aspect-ratio:var(--card,9/16);border-radius:12px;overflow:hidden;background:#e9dccb}
.rs-img img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .6s ease}
.rs-card:hover .rs-img img{transform:scale(1.04)}
.rs-img .rs-p{position:absolute;left:.6rem;bottom:.6rem;width:2rem;height:2rem;border-radius:50%;background:rgba(246,241,230,.92);color:#5b1322;display:flex;align-items:center;justify-content:center}
.rs-img .rs-p svg{width:10px;height:10px;margin-left:2px}
.rs-t{font-family:var(--serif);font-size:clamp(1.05rem,1.5vw,1.3rem);line-height:1.05;margin-top:.55rem}
.rs-c{font-size:.6rem;letter-spacing:.14em;text-transform:uppercase;margin-top:.3rem;color:var(--rose)}
@media (max-width:1100px){.rs-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:760px){.rs-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem .7rem}.rs-img{border-radius:10px}}

/* the full-screen feed */
.rv{position:fixed;inset:0;z-index:300;background:#140a08;color:#fff}
.rv[hidden]{display:none}
.rv-feed{position:absolute;inset:0;overflow-y:auto;overscroll-behavior:contain;scroll-snap-type:y mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.rv-feed::-webkit-scrollbar{display:none}
.rv-item{position:relative;height:100dvh;scroll-snap-align:start;scroll-snap-stop:always;display:flex;align-items:center;justify-content:center;overflow:hidden}
.rv-frame{position:relative;height:100%;aspect-ratio:9/16;max-width:100%;background:#000;overflow:hidden}
.rv-frame>img,.rv-frame>video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.rv-frame>video{z-index:1}
.rv-frame.wide>video{object-fit:contain}
.rv-frame.wide>img{filter:blur(22px) brightness(.55);transform:scale(1.15)}
@media (max-width:760px){.rv-frame{width:100%;aspect-ratio:auto}}
.rv-info{position:absolute;left:0;right:0;bottom:0;z-index:3;padding:5rem 1.1rem calc(1.4rem + env(safe-area-inset-bottom,0px));background:linear-gradient(0deg,rgba(20,8,6,.78),rgba(20,8,6,0));pointer-events:none}
.rv-info .caps{margin:0 0 .45rem;color:rgba(255,255,255,.82);font-size:.6rem}
.rv-info h4{font-family:var(--serif);font-weight:400;font-size:2rem;line-height:1;margin:0}
.rv-info p{margin:.45rem 0 0;font-size:.88rem;line-height:1.35;color:rgba(255,255,255,.88);max-width:26em}
.rv-n{position:absolute;top:calc(1rem + env(safe-area-inset-top,0px));left:1.1rem;z-index:4;font-size:.62rem;letter-spacing:.2em;color:rgba(255,255,255,.8)}
.rv-bar{position:absolute;left:0;right:0;bottom:0;height:3px;z-index:4;background:rgba(255,255,255,.18)}
.rv-bar i{display:block;height:100%;width:0;background:var(--rose-soft)}
.rv-paused{position:absolute;inset:0;margin:auto;width:4.2rem;height:4.2rem;border-radius:50%;z-index:4;background:rgba(246,241,230,.9);color:#5b1322;display:none;align-items:center;justify-content:center;pointer-events:none}
.rv-paused svg{width:18px;height:18px;margin-left:4px}
.rv-item.paused .rv-paused{display:flex}
.rv-ui{position:fixed;top:calc(.7rem + env(safe-area-inset-top,0px));right:.8rem;z-index:310;display:flex;gap:.5rem}
.rv-ui button,.rv-nav button{all:unset;box-sizing:border-box;cursor:pointer;width:2.75rem;height:2.75rem;border-radius:50%;background:rgba(20,8,6,.45);color:#fff;display:flex;align-items:center;justify-content:center;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.rv-ui button:focus-visible,.rv-nav button:focus-visible{outline:2px solid #fff}
.rv-ui svg,.rv-nav svg{width:20px;height:20px}
.rv-ui .on{display:none}.rv.sound .rv-ui .on{display:block}.rv.sound .rv-ui .off{display:none}
.rv-nav{position:fixed;right:1.4rem;top:50%;transform:translateY(-50%);z-index:310;display:none;flex-direction:column;gap:.7rem}
.rv-hint{position:fixed;left:50%;bottom:calc(6.5rem + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:310;font-size:.62rem;letter-spacing:.2em;text-transform:uppercase;background:rgba(20,8,6,.55);padding:.55rem .9rem;border-radius:99px;pointer-events:none;transition:opacity .6s ease}
.rv-hint.gone{opacity:0}
.rv-hint .k{display:none}
@media (min-width:761px){
  .rv-frame{aspect-ratio:var(--a,.5625);height:auto;width:min(92vw,calc(94dvh * var(--a,.5625)));border-radius:14px}
  .rv-nav{display:flex}
  .rv-hint .t{display:none}.rv-hint .k{display:inline}
  .rv-n{top:1rem}
  .rv-info{padding-left:1.4rem;padding-right:1.4rem}
}
html.rv-open,html.rv-open body{overflow:hidden}
</style>"""


def card(i, r):
    slug, vid, poster, title, label, line = r
    t = html.escape(title)
    cp = f"media/c_{slug}.jpg"
    if (ROOT / cp).exists():
        poster = cp
    return (f'<button class="rs-card" type="button" data-reel="{i}" aria-label="Watch {t}">'
            f'<span class="rs-img"><img src="{poster}" alt="" loading="lazy" decoding="async"><span class="rs-p">{PLAY}</span></span>'
            f'<span class="rs-t">{t}</span><span class="rs-c">{html.escape(label)}</span></button>')


def block(REELS, ratio, caps):
    cards = "\n      ".join(card(i, r) for i, r in enumerate(REELS))
    data = json.dumps([dict(s=r[0], v=r[1], p=r[2], t=r[3], l=r[4], d=r[5], a=aspect(r[1])) for r in REELS], ensure_ascii=False)
    return f"""<!--REELS-->
  <section id="all-reels" data-theme="light" style="--card:{ratio}">
    <div class="rs-head">
      <p class="caps">{caps} · {len(REELS)} pieces</p>
      <h3>Tap one. <em>Swipe up for the next.</em></h3>
    </div>
    <div class="rs-grid">
      {cards}
    </div>
  </section>

  <div class="rv" id="rv" hidden role="dialog" aria-modal="true" aria-label="{caps}">
    <div class="rv-feed" id="rvFeed"></div>
    <div class="rv-ui">
      <button type="button" id="rvSnd" aria-label="Sound on or off"><svg class="off" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 9l5 6M22 9l-5 6"/></svg><svg class="on" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 8.5a5 5 0 0 1 0 7M19.5 6a8.5 8.5 0 0 1 0 12"/></svg></button>
      <button type="button" id="rvX" aria-label="Close"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg></button>
    </div>
    <div class="rv-nav">
      <button type="button" id="rvUp" aria-label="Previous"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg></button>
      <button type="button" id="rvDn" aria-label="Next"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>
    </div>
    <div class="rv-hint" id="rvHint"><span class="t">Swipe up for the next</span><span class="k">Scroll or press ↓ for the next</span></div>
  </div>
  <script>window.REELS={data};</script>
  <!--/REELS-->"""


JS = r"""<script>/*REELSJS*/
(function(){
  var R = window.REELS || [], rv = document.getElementById('rv'), feed = document.getElementById('rvFeed');
  if(!rv || !R.length) return;
  var PLAY = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 0l9 5-9 5z" fill="currentColor"/></svg>';
  var items = [], cur = -1, built = false, io = null, pushed = false, raf = 0;
  /* ONE video element travels from item to item: once a tap unlocks sound on iOS,
     the next reels keep it, and only one film is ever decoded (Safari memory). */
  var v = document.createElement('video');
  v.setAttribute('playsinline',''); v.playsInline = true; v.loop = true; v.preload = 'auto'; v.muted = true;
  function build(){
    if(built) return; built = true;
    R.forEach(function(r, i){
      var it = document.createElement('div'); it.className = 'rv-item'; it.dataset.i = i;
      it.innerHTML = '<div class="rv-frame"><img src="'+r.p+'" alt="" decoding="async"'+(i>2?' loading="lazy"':'')+'>'+
        '<div class="rv-paused">'+PLAY+'</div><div class="rv-bar"><i></i></div>'+
        '<span class="rv-n">'+String(i+1).padStart(2,'0')+' / '+String(R.length).padStart(2,'0')+'</span>'+
        '<div class="rv-info"><p class="caps"></p><h4></h4><p class="d"></p></div></div>';
      var fr0 = it.querySelector('.rv-frame'); fr0.style.setProperty('--a', r.a || .5625); if((r.a||0) > 1) fr0.classList.add('wide');
      it.querySelector('.caps').textContent = r.l; it.querySelector('h4').textContent = r.t; it.querySelector('.d').textContent = r.d;
      it.querySelector('.rv-frame').addEventListener('click', function(){
        if(+it.dataset.i !== cur) return;
        if(v.paused){ v.play().catch(function(){}); it.classList.remove('paused'); }
        else { v.pause(); it.classList.add('paused'); }
      });
      feed.appendChild(it); items.push(it);
    });
    io = new IntersectionObserver(function(es){
      es.forEach(function(e){ if(e.isIntersecting && e.intersectionRatio > .6) activate(+e.target.dataset.i); });
    }, {root: feed, threshold: [.6]});
    items.forEach(function(it){ io.observe(it); });
  }
  function tick(){
    if(cur >= 0 && v.duration){ var b = items[cur].querySelector('.rv-bar i'); b.style.width = (100*v.currentTime/v.duration)+'%'; }
    raf = requestAnimationFrame(tick);
  }
  function activate(i){
    if(i === cur || i < 0 || i >= R.length) return;
    if(cur >= 0) items[cur].classList.remove('paused');
    cur = i;
    var fr = items[i].querySelector('.rv-frame');
    v.pause(); fr.appendChild(v);
    v.src = R[i].v; v.currentTime = 0;
    v.onloadedmetadata = function(){ if(v.videoWidth > v.videoHeight) fr.classList.add('wide'); };
    v.play().catch(function(){ v.muted = true; rv.classList.remove('sound'); v.play().catch(function(){}); });
    if(history.replaceState && pushed) history.replaceState({rv:1}, '', '#'+R[i].s);
  }
  function open(i, withSound){
    build();
    rv.hidden = false; document.documentElement.classList.add('rv-open');
    document.querySelectorAll('#top video').forEach(function(x){ try{ x.pause(); }catch(e){} });
    if(withSound){ v.muted = false; rv.classList.add('sound'); }
    feed.scrollTop = i * feed.clientHeight; cur = -1; activate(i);
    if(!pushed){ history.pushState({rv:1}, '', '#'+R[i].s); pushed = true; }
    cancelAnimationFrame(raf); raf = requestAnimationFrame(tick);
    var h = document.getElementById('rvHint'); h.classList.remove('gone'); setTimeout(function(){ h.classList.add('gone'); }, 2600);
    document.getElementById('rvX').focus({preventScroll:true});
  }
  function close(fromPop){
    if(rv.hidden) return;
    v.pause(); v.removeAttribute('src'); v.load(); cur = -1;
    cancelAnimationFrame(raf);
    rv.hidden = true; document.documentElement.classList.remove('rv-open');
    if(pushed && !fromPop){ pushed = false; history.back(); } else pushed = false;
  }
  function go(d){ var n = Math.max(0, Math.min(R.length-1, (cur < 0 ? 0 : cur) + d)); feed.scrollTo({top: n*feed.clientHeight, behavior:'smooth'}); }
  document.getElementById('rvX').addEventListener('click', function(){ close(false); });
  document.getElementById('rvUp').addEventListener('click', function(){ go(-1); });
  document.getElementById('rvDn').addEventListener('click', function(){ go(1); });
  document.getElementById('rvSnd').addEventListener('click', function(){
    v.muted = !v.muted; rv.classList.toggle('sound', !v.muted); if(v.paused) v.play().catch(function(){});
  });
  window.addEventListener('popstate', function(){ if(!rv.hidden) close(true); });
  document.addEventListener('keydown', function(e){
    if(rv.hidden) return;
    if(e.key === 'Escape'){ e.preventDefault(); close(false); }
    else if(e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === 'j'){ e.preventDefault(); go(1); }
    else if(e.key === 'ArrowUp' || e.key === 'PageUp' || e.key === 'k'){ e.preventDefault(); go(-1); }
    else if(e.key === 'm'){ document.getElementById('rvSnd').click(); }
  });
  window.addEventListener('resize', function(){ if(!rv.hidden && cur >= 0) feed.scrollTop = cur * feed.clientHeight; });
  document.querySelectorAll('[data-reel]').forEach(function(b){
    b.addEventListener('click', function(){ open(+b.dataset.reel, true); });
  });
  /* the banners' "Play film" buttons open the feed too (the screens keep playing inline) */
  var idx = {}; R.forEach(function(r, i){ idx[r.s] = i; });
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.tv-btn[data-film],.mbtn[data-film]');
    if(!b || !(b.getAttribute('data-film') in idx)) return;
    e.preventDefault(); e.stopPropagation(); open(idx[b.getAttribute('data-film')], true);
  }, true);
  /* deep link: /work/social/#tobogan opens that reel (muted until a tap) */
  var h0 = location.hash.slice(1);
  if(h0 in idx){ history.replaceState(null, '', location.pathname); open(idx[h0], false); }
})();
</script>"""


def main():
    for rel, REELS, slug, label, ratio, caps in PAGES:
        page = ROOT / rel
        s = page.read_text(encoding="utf-8")
        s = re.sub(r"<style>/\*REELSCSS\*/.*?</style>\n?", "", s, flags=re.S)
        s = re.sub(r"<script>/\*REELSJS\*/.*?</script>\n?", "", s, flags=re.S)
        s = re.sub(r"<!--REELS-->.*?<!--/REELS-->\n?", "", s, flags=re.S)
        s = s.replace("</head>", CSS + "\n</head>", 1)
        assert "<!--/GEN-->" in s
        s = s.replace("<!--/GEN-->", "<!--/GEN-->\n\n  " + block(REELS, ratio, caps) + "\n", 1)
        s = s.replace("</body>", JS + "\n</body>", 1)
        page.write_text(s, encoding="utf-8")
        n = len(REELS)
        for p in [ROOT / "index.html", *ROOT.glob("work/**/index.html")]:
            t = p.read_text(encoding="utf-8")
            t2 = re.sub(rf'(href="(?:/work/{slug}/|#{slug})"[^>]*>{label} <span>)\d+(</span>)', rf"\g<1>{n}\2", t)
            t2 = re.sub(rf'(href="/work/{slug}/">See all )\d+', rf"\g<1>{n}", t2)
            t2 = re.sub(rf'(<section class="cat-div" id="{slug}"[^>]*><div class="in">\s*<p class="caps">)[^<]*(</p>)',
                        rf"\g<1>{n} pieces · swipe through them all\2", t2)
            for a, b in BANNER_SWAP.items():
                t2 = t2.replace(f'data-film="{a}"', f'data-film="{b}"').replace(f"films/{a}.mp4", f"films/{b}.mp4").replace(f"media/{a}.jpg", f"media/{b}.jpg")
            if t2 != t:
                p.write_text(t2, encoding="utf-8")
        print("ok", rel, n)


if __name__ == "__main__":
    main()
