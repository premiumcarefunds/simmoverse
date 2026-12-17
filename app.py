# =====================================================================
#  SIMMOVERSE  -  single-file website (Flask)
# =====================================================================
#
#  ✏️  EDIT SECTION  -  yahan sirf chote-mote texts badalne hain.
#  Quotes ("...") ke andar ka text change karo, baaki mat chhedo.
#
# =====================================================================

SITE_NAME      = "Simmoverse"                      # site ka main naam (sabse upar)
SITE_TAGLINE   = "All information of my cute friend Simmo"   # naam ke neeche chhota text

SECTION_1_NAME = "Basic Info"      # Section 1  -> file: "Our Story.txt"
SECTION_2_NAME = "Contacts"        # Section 2  -> file: "Letters.txt"
SECTION_3_NAME = "Memories"       # Section 3  -> images folder (neeche)

# Section 3 ke images ka folder (ye folder app.py ke saath hi hona chahiye)
MEMORIES_FOLDER = "memories"

# Home page ka video background (optional). Isi folder me is naam ki file
# daal do. Agar file nahi mili to sundar cherry-blossom animation chalega.
BG_VIDEO_FILE = "background.mp4"

CLICK_TEXT      = "Click here for watch"   # har section card par
SCROLL_HINT     = "scroll down"            # home page ke neeche hint
BACK_TEXT       = "Home"                   # back button ka text
DOWNLOAD_TEXT   = "Download"               # image ke neeche button
FOOTER_TEXT     = "made with love, in winter"
NO_TEXT_MESSAGE   = "Is section ki text file abhi nahi mili."
NO_IMAGES_MESSAGE = "Abhi koi image nahi mili."

# =====================================================================
#  ⛔  NEECHE KA CODE EDIT KARNE KI ZAROORAT NAHI  ⛔
# =====================================================================

import os
import re
from pathlib import Path

from flask import Flask, abort, render_template, send_file, send_from_directory
from jinja2 import DictLoader

BASE_DIR = Path(__file__).resolve().parent
IMAGE_EXTS = {".webp", ".jpg", ".jpeg", ".png", ".gif", ".avif"}

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = False


# ----------------------------- helpers -------------------------------
def natural_key(name):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def sections():
    return [
        {"id": 1, "name": SECTION_1_NAME, "url": "/s/1"},
        {"id": 2, "name": SECTION_2_NAME, "url": "/s/2"},
        {"id": 3, "name": SECTION_3_NAME, "url": "/memories"},
    ]


def find_text_file(section_name):
    """<section name>.txt dhundta hai (capital/small ka farak nahi padta)."""
    wanted = f"{section_name}.txt".lower().strip()
    try:
        for f in BASE_DIR.iterdir():
            if f.is_file() and f.name.lower().strip() == wanted:
                return f
    except OSError:
        pass
    return None


def read_text(path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    return raw.decode("utf-8", errors="replace")


def list_images():
    folder = BASE_DIR / MEMORIES_FOLDER
    if not folder.is_dir():
        return []
    files = [f.name for f in folder.iterdir()
             if f.is_file() and f.suffix.lower() in IMAGE_EXTS]
    return sorted(files, key=natural_key)


def video_available():
    return (BASE_DIR / BG_VIDEO_FILE).is_file()


@app.context_processor
def inject_globals():
    return dict(
        SITE_NAME=SITE_NAME,
        FOOTER_TEXT=FOOTER_TEXT,
        BACK_TEXT=BACK_TEXT,
    )


@app.after_request
def add_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


# ------------------------------ routes -------------------------------
@app.route("/")
def home():
    return render_template(
        "home.html",
        sections=sections(),
        tagline=SITE_TAGLINE,
        click_text=CLICK_TEXT,
        scroll_hint=SCROLL_HINT,
        has_video=video_available(),
    )


@app.route("/s/<int:sid>")
def text_section(sid):
    if sid not in (1, 2):
        abort(404)
    name = SECTION_1_NAME if sid == 1 else SECTION_2_NAME
    path = find_text_file(name)
    content = read_text(path).strip() if path else ""
    return render_template(
        "text.html", title=name, content=content, empty_msg=NO_TEXT_MESSAGE,
    )


@app.route("/memories")
def memories():
    return render_template(
        "memories.html",
        title=SECTION_3_NAME,
        images=list_images(),
        folder=MEMORIES_FOLDER,
        download_text=DOWNLOAD_TEXT,
        empty_msg=NO_IMAGES_MESSAGE,
    )


@app.route("/img/<path:filename>")
def serve_image(filename):
    if Path(filename).suffix.lower() not in IMAGE_EXTS:
        abort(404)
    return send_from_directory(BASE_DIR / MEMORIES_FOLDER, filename, max_age=86400)


@app.route("/download/<path:filename>")
def download_image(filename):
    if Path(filename).suffix.lower() not in IMAGE_EXTS:
        abort(404)
    return send_from_directory(
        BASE_DIR / MEMORIES_FOLDER, filename, as_attachment=True
    )


@app.route("/bg-video")
def bg_video():
    path = BASE_DIR / BG_VIDEO_FILE
    if not path.is_file():
        abort(404)
    return send_file(path, conditional=True, max_age=86400)


@app.route("/healthz")
def healthz():
    return "ok", 200


@app.errorhandler(404)
def not_found(_e):
    return render_template("notfound.html"), 404


# ---------------------------- templates ------------------------------
BASE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#1c2340">
<title>{% block title %}{{ SITE_NAME }}{% endblock %}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --night:#1c2340; --dusk:#3b3160; --rose:#7a4a71;
  --petal:#ffc3d1; --snow:#f6f8ff; --ink:#fdf7fb;
  --glass:rgba(255,255,255,.10); --glass-line:rgba(255,255,255,.28);
  --serif:'Gowun Batang','Noto Serif KR',Georgia,serif;
  --sans:'Poppins',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html{scroll-behavior:smooth}
body{
  min-height:100vh;min-height:100svh;color:var(--ink);font-family:var(--sans);
  background:linear-gradient(165deg,var(--night) 0%,var(--dusk) 55%,var(--rose) 100%) fixed;
  overflow-x:hidden;-webkit-font-smoothing:antialiased;
}
#fx{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:1}
.page{position:relative;z-index:2}
a{color:inherit;text-decoration:none}
.back{
  position:fixed;top:max(14px,env(safe-area-inset-top));left:14px;z-index:20;
  display:inline-flex;align-items:center;gap:8px;padding:10px 18px 10px 14px;
  border-radius:999px;background:rgba(28,35,64,.55);border:1px solid var(--glass-line);
  -webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);
  font-size:.92rem;font-weight:500;transition:background .25s,transform .2s;
}
.back:hover{background:rgba(28,35,64,.8)}
.back:active{transform:scale(.96)}
.back svg{width:18px;height:18px}
footer{text-align:center;padding:36px 16px calc(36px + env(safe-area-inset-bottom));
  font-family:var(--serif);font-size:.95rem;opacity:.7;letter-spacing:.04em}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
{% block css %}{% endblock %}
</style>
</head>
<body class="{% block bodyclass %}{% endblock %}">
<canvas id="fx" data-petals="{% block petals %}14{% endblock %}" data-snow="{% block snow %}45{% endblock %}"></canvas>
<div class="page">
{% block body %}{% endblock %}
</div>
<script>
(function(){
  var c=document.getElementById('fx'); if(!c) return;
  var ctx=c.getContext('2d'), W=0, H=0, items=[];
  var small=window.innerWidth<700;
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var nP=parseInt(c.dataset.petals,10)||0, nS=parseInt(c.dataset.snow,10)||0;
  if(small){nP=Math.round(nP*.7);nS=Math.round(nS*.6);}
  if(reduce){nP=Math.min(nP,4);nS=Math.min(nS,10);}
  function size(){
    var d=Math.min(window.devicePixelRatio||1,2);
    W=window.innerWidth;H=window.innerHeight;
    c.width=W*d;c.height=H*d;ctx.setTransform(d,0,0,d,0,0);
  }
  function make(type,top){
    var p=type==='p';
    return {t:type,x:Math.random()*W,y:top?-20-Math.random()*H*.4:Math.random()*H,
      r:p?5+Math.random()*5:1+Math.random()*2.2,
      vy:p?.5+Math.random()*.8:.3+Math.random()*.7,
      vx:(Math.random()-.5)*.4,rot:Math.random()*6.28,vr:(Math.random()-.5)*.04,
      sw:p?20+Math.random()*30:8+Math.random()*14,ph:Math.random()*6.28,
      a:p?.75+Math.random()*.25:.5+Math.random()*.5};
  }
  function init(){items=[];for(var i=0;i<nP;i++)items.push(make('p'));for(var j=0;j<nS;j++)items.push(make('s'));}
  function petal(o){
    var r=o.r;ctx.save();ctx.translate(o.x,o.y);ctx.rotate(o.rot);
    ctx.globalAlpha=o.a;ctx.fillStyle='#ffc3d1';ctx.beginPath();
    ctx.moveTo(0,-r*1.3);
    ctx.bezierCurveTo(r*1.1,-r*.8,r*1.0,r*.9,0,r*1.2);
    ctx.bezierCurveTo(-r*1.0,r*.9,-r*1.1,-r*.8,0,-r*1.3);
    ctx.fill();
    ctx.fillStyle='rgba(255,255,255,.35)';ctx.beginPath();
    ctx.ellipse(-r*.2,-r*.3,r*.25,r*.55,0,0,6.28);ctx.fill();
    ctx.restore();
  }
  function snow(o){
    ctx.globalAlpha=o.a;ctx.fillStyle='#f6f8ff';ctx.beginPath();
    ctx.arc(o.x,o.y,o.r,0,6.28);ctx.fill();
  }
  var last=0,running=true;
  function frame(ts){
    if(!running)return;
    var dt=Math.min((ts-last)/16.67||1,3);last=ts;
    ctx.clearRect(0,0,W,H);
    for(var i=0;i<items.length;i++){
      var o=items[i];
      o.y+=o.vy*dt;o.ph+=.012*dt;
      o.x+=(o.vx+Math.sin(o.ph)*(o.sw/60))*dt;
      o.rot+=o.vr*dt;
      if(o.y>H+20||o.x<-30||o.x>W+30){items[i]=make(o.t,true);if(Math.random()<.5)items[i].x=Math.random()*W;continue;}
      if(o.t==='p')petal(o);else snow(o);
    }
    requestAnimationFrame(frame);
  }
  document.addEventListener('visibilitychange',function(){
    if(document.hidden){running=false;}else if(!running){running=true;last=performance.now();requestAnimationFrame(frame);}
  });
  var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){size();},150);});
  size();init();requestAnimationFrame(frame);
})();
</script>
{% block scripts %}{% endblock %}
</body>
</html>
"""

HOME = r"""{% extends "base.html" %}
{% block css %}
.hero{position:relative;min-height:100vh;min-height:100svh;display:flex;flex-direction:column;
  align-items:center;justify-content:center;text-align:center;padding:24px;overflow:hidden}
.bgvideo{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;z-index:0}
.veil{position:fixed;inset:0;z-index:0;
  background:linear-gradient(180deg,rgba(28,35,64,.45),rgba(59,49,96,.35) 50%,rgba(28,35,64,.7))}
.hero h1{font-family:var(--serif);font-weight:700;font-size:clamp(2.8rem,14vw,6.5rem);
  letter-spacing:.04em;line-height:1.05;text-shadow:0 4px 30px rgba(0,0,0,.45);
  animation:rise 1.4s cubic-bezier(.2,.7,.2,1) both}
.hero p.tag{margin-top:18px;font-family:var(--serif);font-size:clamp(1.05rem,4.2vw,1.5rem);
  opacity:.9;letter-spacing:.06em;text-shadow:0 2px 14px rgba(0,0,0,.4);
  animation:rise 1.4s .35s cubic-bezier(.2,.7,.2,1) both}
.hint{position:absolute;bottom:calc(28px + env(safe-area-inset-bottom));left:0;right:0;
  display:flex;flex-direction:column;align-items:center;gap:6px;font-size:.85rem;opacity:.8;
  letter-spacing:.08em;animation:bob 2.4s ease-in-out infinite}
.hint svg{width:22px;height:22px}
@keyframes rise{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(8px)}}
.cards{max-width:640px;margin:0 auto;padding:40px 20px 10px;display:flex;flex-direction:column;gap:22px}
.card{display:block;padding:34px 26px;border-radius:26px;background:var(--glass);
  border:1px solid var(--glass-line);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px);
  box-shadow:0 18px 50px rgba(10,12,35,.35);position:relative;overflow:hidden;
  transition:transform .3s,background .3s,border-color .3s}
.card::before{content:"";position:absolute;right:-40px;top:-40px;width:130px;height:130px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,195,209,.45),transparent 70%)}
.card:hover{background:rgba(255,255,255,.16);border-color:rgba(255,195,209,.6)}
.card:active{transform:scale(.98)}
.card h2{font-family:var(--serif);font-weight:700;font-size:clamp(1.7rem,7vw,2.2rem);margin-bottom:14px}
.card .go{display:inline-flex;align-items:center;gap:10px;font-size:1rem;font-weight:500;color:var(--petal)}
.card .go svg{width:20px;height:20px;transition:transform .3s}
.card:hover .go svg{transform:translateX(5px)}
.reveal{opacity:0;transform:translateY(34px);transition:opacity .8s ease,transform .8s ease}
.reveal.in{opacity:1;transform:none}
{% endblock %}
{% block body %}
{% if has_video %}
<video class="bgvideo" autoplay muted loop playsinline preload="auto" aria-hidden="true">
  <source src="/bg-video" type="video/mp4">
</video>
<div class="veil"></div>
{% endif %}
<header class="hero">
  <h1>{{ SITE_NAME }}</h1>
  {% if tagline %}<p class="tag">{{ tagline }}</p>{% endif %}
  <div class="hint">
    <span>{{ scroll_hint }}</span>
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>
  </div>
</header>
<main class="cards">
  {% for s in sections %}
  <a class="card reveal" href="{{ s.url }}">
    <h2>{{ s.name }}</h2>
    <span class="go">{{ click_text }}
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
    </span>
  </a>
  {% endfor %}
</main>
<footer>{{ FOOTER_TEXT }}</footer>
{% endblock %}
{% block scripts %}
<script>
(function(){
  var els=document.querySelectorAll('.reveal');
  if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in')});return;}
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});
  },{threshold:.15});
  els.forEach(function(e){io.observe(e)});
})();
</script>
{% endblock %}
"""

BACK_BTN = r"""<a class="back" href="/" aria-label="{{ BACK_TEXT }}">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>
  {{ BACK_TEXT }}
</a>"""

TEXT = r"""{% extends "base.html" %}
{% block title %}{{ title }} - {{ SITE_NAME }}{% endblock %}
{% block css %}
.wrap{max-width:720px;margin:0 auto;padding:calc(84px + env(safe-area-inset-top)) 18px 20px}
h1.t{font-family:var(--serif);font-size:clamp(2.2rem,10vw,3.6rem);text-align:center;margin-bottom:28px;
  text-shadow:0 4px 24px rgba(0,0,0,.4);animation:rise 1s both}
.paper{padding:30px 24px;border-radius:26px;background:rgba(255,255,255,.11);
  border:1px solid var(--glass-line);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px);
  box-shadow:0 18px 50px rgba(10,12,35,.35);animation:rise 1s .2s both}
.txt{font-family:var(--serif);font-size:clamp(1.25rem,5vw,1.55rem);line-height:1.95;
  white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word}
.empty{text-align:center;opacity:.8;font-size:1.1rem}
@keyframes rise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
{% endblock %}
{% block body %}
""" + BACK_BTN + r"""
<main class="wrap">
  <h1 class="t">{{ title }}</h1>
  <div class="paper">
    {% if content %}<div class="txt">{{ content }}</div>
    {% else %}<p class="empty">{{ empty_msg }}</p>{% endif %}
  </div>
</main>
<footer>{{ FOOTER_TEXT }}</footer>
{% endblock %}
"""

MEMORIES = r"""{% extends "base.html" %}
{% block title %}{{ title }} - {{ SITE_NAME }}{% endblock %}
{% block bodyclass %}gallery{% endblock %}
{% block petals %}8{% endblock %}
{% block snow %}30{% endblock %}
{% block css %}
html{scroll-snap-type:y proximity}
.slide{min-height:100vh;min-height:100svh;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:18px;padding:calc(70px + env(safe-area-inset-top)) 16px calc(26px + env(safe-area-inset-bottom));
  scroll-snap-align:center}
.frame{padding:8px;border-radius:22px;background:var(--glass);border:1px solid var(--glass-line);
  box-shadow:0 18px 50px rgba(10,12,35,.45);max-width:100%}
.frame img{display:block;max-width:100%;max-height:calc(100svh - 190px);max-height:calc(100vh - 190px);
  max-height:calc(100svh - 190px);width:auto;height:auto;border-radius:16px;object-fit:contain;background:rgba(0,0,0,.15)}
.dl{display:inline-flex;align-items:center;gap:10px;padding:13px 28px;border-radius:999px;
  background:linear-gradient(135deg,#ffc3d1,#e9a0bd);color:#3a1d33;font-weight:600;font-size:1rem;
  box-shadow:0 10px 26px rgba(233,160,189,.4);transition:transform .2s,box-shadow .2s}
.dl:active{transform:scale(.95)}
.dl svg{width:20px;height:20px}
.empty{min-height:100svh;display:flex;align-items:center;justify-content:center;text-align:center;
  padding:24px;font-size:1.15rem;opacity:.85}
{% endblock %}
{% block body %}
""" + BACK_BTN + r"""
{% if images %}
  {% for img in images %}
  <section class="slide">
    <div class="frame">
      <img src="/img/{{ img | urlencode }}" alt="{{ title }} {{ loop.index }}"
           {% if loop.index > 2 %}loading="lazy"{% endif %} decoding="async">
    </div>
    <a class="dl" href="/download/{{ img | urlencode }}" download="{{ img }}">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 10l5 5 5-5M5 20h14"/></svg>
      {{ download_text }}
    </a>
  </section>
  {% endfor %}
{% else %}
  <p class="empty">{{ empty_msg }}</p>
{% endif %}
<footer>{{ FOOTER_TEXT }}</footer>
{% endblock %}
"""

NOTFOUND = r"""{% extends "base.html" %}
{% block css %}
.nf{min-height:100svh;display:flex;flex-direction:column;align-items:center;justify-content:center;
  text-align:center;gap:18px;padding:24px}
.nf h1{font-family:var(--serif);font-size:4rem}
{% endblock %}
{% block body %}
""" + BACK_BTN + r"""
<div class="nf"><h1>404</h1><p>Ye page nahi mila.</p></div>
{% endblock %}
"""

app.jinja_loader = DictLoader({
    "base.html": BASE,
    "home.html": HOME,
    "text.html": TEXT,
    "memories.html": MEMORIES,
    "notfound.html": NOTFOUND,
})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
