#!/usr/bin/env python3
"""Generate the two GitHub Pages routes from the offline teaching examples."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/aglitskaya07/video-close-reading"
BASE = "https://aglitskaya07.github.io/video-close-reading/"

THEME = """
header .brand{display:flex;align-items:center;gap:12px;color:var(--ink);font-weight:620;font-size:1rem;text-decoration:none;letter-spacing:-.02em}
.brand svg{height:25px;width:34px;color:var(--accent)}
header .links,.locale{display:flex;align-items:center;gap:15px}
.locale{gap:4px;font-size:.81rem}
.links a,footer a{color:inherit;text-underline-offset:.2em}
.links a{font-size:.85rem;text-decoration:none;display:inline-flex;align-items:center;min-height:36px}
.links a:hover,.locale a:hover{color:var(--accent);text-decoration:underline}
.links .download{border:1px solid var(--rule);border-radius:5px;padding:4px 12px}
.locale a,.locale span{padding:5px 7px;font-size:.8rem}
.locale span{color:var(--accent);font-weight:700}
html{scroll-padding-top:12px}
h1{font-size:clamp(34px,4.2vw,62px)}
#arc{display:flex;align-items:center;justify-content:space-between}
#acts{gap:2px;border:0;margin:0;padding:0}
#arc{border-block:1px solid var(--rule);margin:18px 0;padding:6px 0}
#acts button{font-weight:550}
#acts button[aria-current=true]{border-bottom:2px solid var(--accent);background:none;border-radius:0}
#time{font-size:.86rem}
#test{background:#f2eee7;padding:15px 18px 17px;border:none;border-radius:5px}
#ask{font-family:Georgia,serif;font-size:1.28rem;line-height:1.3}
#takes{margin:15px 0 11px;gap:8px}#takes button{font-weight:600;flex:1;background:var(--ink);color:#fff;border:1px solid transparent;min-height:46px;font-size:.96rem}
#takes button:before{content:'▶';font-size:.71em;margin-right:.65em}
#takes button:hover,#takes button.playing{background:var(--accent);color:white}
#takes button.playing:before{content:'❚❚';font-size:.62em}
#takes button[data-heard=true]:not(.playing):before{content:'✓'}
#show{color:var(--accent);padding:3px 0;font-weight:600;border:none;min-height:29px;font-size:.89rem}
#show:after{content:" ↓"}#show[aria-expanded=true]:after{content:" ↑"}
#show:hover{background:none;text-decoration:underline;text-underline-offset:3px}
#reveal p{font-size:.93rem}
#reveal p:last-child{padding-top:6px}
#cue{align-items:baseline;min-height:58px}
#stage{border:1px solid var(--rule);background:#f1ede4;cursor:pointer}
#stage video{object-fit:cover}
@media(min-width:631px) and (max-width:850px){article{display:flex;flex-direction:column}article #test{order:-1;margin-top:0;margin-bottom:12px}}
#hint{font-size:1rem}
#speed{min-width:72px}
#play{min-width:85px}
footer{max-width:none;display:grid;grid-template-columns:1fr 1fr;gap:2rem}
footer h3{margin:0 0 .7rem}
footer .tail{grid-column:1/-1;border-top:1px solid var(--rule);padding:14px 0;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:.87rem}
footer a{color:var(--accent)}
@media(max-width:850px){
  header .brand{font-size:.91rem;gap:7px}header .links{gap:10px}
  #question{font-size:1rem}#arc{margin:12px 0;padding:5px 0}
  .left{display:grid;gap:0}#cue{min-height:0;padding:8px 0}main{gap:12px}
  #act{margin-top:11px}footer{grid-template-columns:1fr;gap:18px}
  #takes{margin:12px 0 7px}#takes button{min-height:42px}
  #test{padding:12px 14px}#ask{font-size:1.1rem}
  #notes button{min-height:43px}#speed{margin-left:auto;min-width:0}
}
@media(max-width:630px){
  header .download,header .repo{display:none!important}
  header{padding:7px 0}.brand svg{width:26px}
  .links .locale a,.links .locale span{min-height:33px;padding:6px;font-size:.86rem}
  h1{font-size:clamp(1.7rem,6.6vw,2.4rem);margin:14px 0 6px}
  #time{display:none}#acts{width:100%;display:flex;justify-content:space-between}
  #acts button{font-size:.82rem;min-height:32px;padding:5px 4px}
  #arc{padding:2px 0}#cue{font-size:.9rem;gap:9px}#hint{font-size:.9rem}
  #clip,#speed,#play,#fromStart{font-size:.79rem;min-height:36px;padding:6px 9px}
  #play{min-width:65px}#fromStart{display:none}
  #test h3{display:none}
  #status:empty{display:none}
  article{display:flex;flex-direction:column}
  article #test{order:-1;margin-top:0;margin-bottom:12px}
  #test #reveal{margin-top:9px}
  #scrub{height:22px}
  #ask{font-size:1.06rem}
  .left:has(#status:empty) #speed{margin-left:auto}
}
@media(max-width:355px){.brand svg{display:none}#acts button{font-size:.73rem}}
@media print{footer{display:block}.tail{display:none!important}}
"""

CONTROLS = """
const compareButtons=()=>Array.from(document.querySelectorAll('#takes button'));
$('film').addEventListener('pause',()=>{
  for(const b of compareButtons()) b.classList.remove('playing')
});
$('takes').addEventListener('click',e=>{
  if(e.target.closest('button.playing') && !f.paused){
    e.stopPropagation();f.pause();
  }
},true);
$('takes').addEventListener('click',e=>{
  const target=e.target.closest('button');
  if(!target)return;
  for(const b of compareButtons())b.classList.toggle('playing',b===target)
});
$('film').addEventListener('playing',()=>{
  const buttons=compareButtons();
  if(!segment||!segment.label||!sc[idx].test)return;
  const n=sc[idx].test.takes.findIndex(q=>q.label===segment.label);
  for(const [j,b] of buttons.entries())b.classList.toggle('playing',j===n);
});
$('film').addEventListener('timeupdate',()=>{
  if(!segment||!segment.label||!sc[idx].test||segment.range[1]-f.currentTime>.28)return;
  const n=sc[idx].test.takes.findIndex(q=>q.label===segment.label);
  const b=compareButtons()[n];if(b)b.dataset.heard='true';
});
$('fromStart').onclick=()=>go(0,true);
$('stage').onclick=()=>$('play').click();
"""


def site(lang):
    ru = lang == 'ru'
    def pick(en, original):
        return original if ru else en
    alt = 'en' if ru else 'ru'
    switch = '../' if ru else 'ru/'
    addr = BASE + ('ru/' if ru else '')
    zip_url = f'{REPO}/blob/main/downloads/video-close-reading-{lang}.zip?raw=true'
    docs = REPO+'/blob/main/README.ru.md' if ru else REPO
    title = pick('Video Close Reading | Interactive demo', 'Разбор видео по сценам | Интерактивный пример')
    intro = pick('Play both cuts of the same silent scene. What do you notice before the ruler arrives?',
                 'Сравни две версии одной сцены без звука. Что ты успеваешь заметить до появления линейки?')
    sample = (ROOT/'downloads'/f'demo-{lang}.html').read_text(encoding="utf-8")
    page = re.sub(r'<title>.*?</title>',f'''<title>{title}</title>
<meta name="description" content="{intro}">
<link rel="canonical" href="{addr}">
<link rel="alternate" hreflang="en" href="{BASE}">
<link rel="alternate" hreflang="ru" href="{BASE}ru/">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{intro}">
<meta property="og:image" content="{BASE}preview-{lang}.png">''',sample,count=1)
    page = page.replace('</style>', THEME+'</style>',1)
    local = f'<span aria-current="true">{lang.upper()}</span>'
    other = f'<a lang="{alt}" hreflang="{alt}" href="{switch}">{alt.upper()}</a>'
    language = (other+local) if ru else (local+other)
    head = f'''<header>
<a class="brand" href="{docs}"><svg viewBox="0 0 36 25" aria-hidden="true"><path d="M1 10v5m4-8v11M9 2v21m4-14v7m5-5v3m5-6v10m4-15v18m4-14v11m4-8v5" stroke="currentColor" stroke-width="2"/></svg>Video Close Reading</a>
<div class="links"><div class="locale" aria-label="{pick('Language','Язык')}">{language}</div>
<a class="repo" href="{docs}">GitHub ↗</a>
<a class="download" href="{zip_url}">{pick('Download skill','Скачать скилл')} ↓</a></div>
</header>'''
    page=re.sub(r'<header>.*?</header>',head,page,flags=re.S,count=1)
    page=re.sub(r'<nav class="row" id="arc" (.*?)></nav>',r'<div id="arc"><nav class="row" id="acts" \1></nav><span id="time"></span></div>',page,count=1)
    page=page.replace("$('arc')","$('acts')")
    page=re.sub(r"\$\('file'\)\.onchange=.*?;\n", "", page, count=1)
    page=page.replace('id="film" controls playsinline', 'id="film" playsinline muted')
    page=page.replace('<select id="speed"', f'''<button id="fromStart">{pick('Play from start','С начала')}</button><select id="speed"''',1)
    page=page.replace('id="show"', 'id="show" aria-expanded="false" aria-controls="reveal"',1)
    page=page.replace("const seen=known.has(i);","const seen=known.has(i);$('show').setAttribute('aria-expanded',seen);")
    page=page.replace("sync();veil();if(media)load(media);", "sync();veil();if(media)load(media);"+CONTROLS)
    page=page.replace('<footer><h2>', '<footer><div><h2>',1).replace('<p id="whole"></p><h3>', '<p id="whole"></p></div><div><h3>',1)
    page=page.replace('</footer>', f'''</div><div class="tail"><a href="{docs}">{pick('How to use it with your own video','Как разобрать свое видео')} ↗</a>
<a href="{zip_url}">{pick('Download the skill','Скачать скилл')} ↓</a></div></footer>''',1)
    page=page.replace("for(const k of ['title','question','coverage','method'])txt(k,d[k]);",
                      "for(const k of ['title','question','coverage','method'])txt(k,d[k]);txt('question',"+repr(intro)+");")
    page=page.replace("media-src 'self' file: blob: data:", "media-src 'self' data:; img-src 'self' data:")
    page=page.replace('</head>','<link rel="icon" href="data:,"></head>',1)
    assert "$('file')" not in page and 'id="acts"' in page and 'id="time"' in page
    path = ROOT/'docs'/('ru' if ru else '')/'index.html'
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(page,encoding='utf-8')


if __name__ == '__main__':
    for lang in ('en','ru'):
        site(lang)
    (ROOT/'docs/.nojekyll').write_text('',encoding='utf-8')
