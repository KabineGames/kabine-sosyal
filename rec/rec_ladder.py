"""Kariyer merdiveni ekran görüntüleri (her basamak) — 'sıfırdan devlet başkanlığına' formatı.
Kullanım: KAB_CHROME=/usr/bin/google-chrome python3 rec_ladder.py [devlet|cb]
"""
import sys, json
sys.path.insert(0, '.')
from harness import *
from setup_js import NEWGAME, KLANG
SUF = '' if KLANG == 'tr' else '_' + KLANG

TOP = {'devlet': 'Devlet Başkanı', 'cb': 'Cumhurbaşkanı'}[sys.argv[1] if len(sys.argv) > 1 else 'devlet']
OUT = SCR / 'rec' / 'v3' / ('ladder_' + (sys.argv[1] if len(sys.argv) > 1 else 'devlet') + SUF)
OUT.mkdir(parents=True, exist_ok=True)

PATCH_PT = """() => { const {G}=window.__cbs; const oc=G.country.bind(G);
  G.country=()=>{ const c=Object.assign({}, oc()); c.offices=Object.assign({}, c.offices, {pt: ['Vereador', 'Prefeito', 'Deputado Federal', 'Ministro', 'Líder do Partido', 'Presidente']}); return c; }; }"""
PATCH = """(top) => { const {G}=window.__cbs; const oc=G.country.bind(G);
  G.country=()=>{ const c=Object.assign({}, oc()); c.offices=Object.assign({}, c.offices, {tr: c.offices.tr.slice(0,5).concat([top])}); return c; }; }"""

with sync_playwright() as p:
    b, ctx, page = open_game(p, lang=KLANG, vw=360, vh=640, dpr=3)
    page.evaluate(NEWGAME, {'country': 'XX', 'city': ('Göbekli Kent' if KLANG == 'tr' else 'Vila Nova')})
    page.evaluate(PATCH, TOP) if KLANG == 'tr' else page.evaluate(PATCH_PT)
    page.evaluate("() => { const {G,Screens}=window.__cbs; G.S.week=3; Screens.game ? Screens.game() : 0; }")
    page.wait_for_timeout(800)
    for t in range(6):
        page.evaluate("(t) => { const {G,Screens}=window.__cbs; G.S.tier=t; G.S.maxTier=t; try{Screens.refresh();}catch(e){} Screens.showTab('career'); window.scrollTo(0,0); document.querySelectorAll('*').forEach(e=>{ if(e.scrollTop) e.scrollTop=0; }); }", t)
        page.wait_for_timeout(500)
        page.screenshot(path=str(OUT / f'tier{t}.png'))
        # ladder box rect, for camera framing in the edit
        r = page.evaluate("() => { const e=document.querySelector('.ladder'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.x,b.y,b.width,b.height]; }")
        (OUT / f'tier{t}.json').write_text(json.dumps({'ladder': r, 'dpr': 2.25}))
    b.close()
print('ok', OUT)
