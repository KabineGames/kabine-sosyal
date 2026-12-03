"""K1 'Ehliyetten 3 kez kaldım' kayıtları: konvoy kazası, kriz kartı, miting (başarılı), terfi (Devlet Başkanı).
Kurgusal ülke 'Yeni Cumhuriyet' (gerçek bayrak yok). Kullanım: python3 rec_k1.py [konvoy card rally promo]
"""
import sys, json, time
sys.path.insert(0, '.')
from harness import *
from setup_js import NEWGAME, KLANG
SUF = '' if KLANG == 'tr' else '_' + KLANG
from bots import RALLY_BOT
V3 = SCR / 'rec' / 'v3'
TOP = 'Devlet Başkanı'
PATCH_PT = """() => { const {G}=window.__cbs; const oc=G.country.bind(G);
  G.country=()=>{ const c=Object.assign({}, oc()); c.offices=Object.assign({}, c.offices, {pt: ['Vereador', 'Prefeito', 'Deputado Federal', 'Ministro', 'Líder do Partido', 'Presidente']}); return c; }; }"""
PATCH = """(top) => { const {G}=window.__cbs; const oc=G.country.bind(G);
  G.country=()=>{ const c=Object.assign({}, oc()); c.offices=Object.assign({}, c.offices, {tr: c.offices.tr.slice(0,5).concat([top])}); return c; }; }"""
LOGGER = """() => { window.__ev = []; new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes) { if (!(n instanceof HTMLElement)) continue;
  const cls = String(n.className || ''); if (/float|banner|verdict|ov/.test(cls)) window.__ev.push([Date.now()/1000, cls.slice(0,30), (n.textContent||'').slice(0,40)]); } })
  .observe(document.body, {childList: true, subtree: true}); }"""

def session(name, fn, tier=0, small=False):
    with sync_playwright() as p:
        b, ctx, page = open_game(p, lang=KLANG, **({'vw': 360, 'vh': 640, 'dpr': 3} if small else {}))
        page.evaluate(NEWGAME, {'country': 'XX', 'city': ('Göbekli Kent' if KLANG == 'tr' else 'Vila Nova')})
        page.evaluate(PATCH, TOP) if KLANG == 'tr' else page.evaluate(PATCH_PT)
        page.evaluate("(t) => { const S=window.__cbs.G.S; S.tier=t; S.maxTier=t; }", tier)
        page.evaluate(LOGGER)
        name = name + SUF; out = V3 / name
        rec = Recorder(page, out)
        marks = fn(page, rec)
        rec.stop()
        ev = page.evaluate("() => window.__ev")
        b.close()
    (out / 'marks.json').write_text(json.dumps(marks, ensure_ascii=False, indent=1))
    (out / 'events.json').write_text(json.dumps([[round(e[0] - rec.t0, 2), e[1], e[2]] for e in ev], ensure_ascii=False))
    print(name, marks, [[round(e[0] - rec.t0, 2), e[2][:24]] for e in ev][:12])

def run_mg(id):
    return """() => { const {G,MG}=window.__cbs; const m=G.missionInfo('%s'); MG.run('%s', G.mgCtx('%s','mission',{title:G.missionTitle(m), mission:m, vars:G.mVars(m)})); }""" % (id, id, id)

def konvoy(page, rec):
    page.evaluate("() => { const {G,Events}=window.__cbs; G.S.week=2; Events.pick=()=>null; G.startWeek(); }"); page.wait_for_timeout(800)
    rec.start(); page.wait_for_timeout(200); m = {'start': rec.mark()}
    page.evaluate(run_mg('konvoy'))
    page.wait_for_selector('.mg-stage canvas', state='visible'); page.wait_for_timeout(500)
    page.mouse.click(240, 400); m['go'] = rec.mark()
    import random; random.seed(len(str(rec.out)))
    t_end = time.time() + 22
    while time.time() < t_end:
        btns = page.locator('[data-d]')
        if btns.count() == 2 and random.random() < 0.55:
            btns.nth(random.randint(0, 1)).dispatch_event('pointerdown')
        page.wait_for_timeout(random.randint(350, 700))
    m['end'] = rec.mark()
    return m

def card(evid, pick):
    def fn(page, rec):
        page.evaluate("(id) => { const {G,Events,C}=window.__cbs; G.S.week=2; Events.pick=()=>C.eventById[id]; }", evid)
        rec.start(); page.wait_for_timeout(300); m = {'start': rec.mark()}
        page.evaluate("() => { window.__cbs.G.startWeek(); }")
        page.wait_for_selector('.choice', state='visible'); m['shown'] = rec.mark(); page.wait_for_timeout(1500)
        bb = page.locator('.choice').nth(pick).bounding_box(); m['tap_xy'] = [bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2]
        m['click'] = rec.mark(); page.locator('.choice').nth(pick).click(); page.wait_for_timeout(2600); m['end'] = rec.mark()
        return m
    return fn

def rally(page, rec):
    page.evaluate("() => { const {G,Events}=window.__cbs; G.S.week=2; Events.pick=()=>null; G.startWeek(); }"); page.wait_for_timeout(900)
    page.evaluate("() => { const {G}=window.__cbs; G.S.wk.mission = G.missionInfo('rally'); window.__cbs.Screens.hub(); }"); page.wait_for_timeout(600)
    rec.start(); page.wait_for_timeout(300); m = {'start': rec.mark()}
    page.evaluate("() => { window.__cbs.G.playMission(); }")
    page.wait_for_selector('#tap', state='visible'); page.wait_for_timeout(600); m['go'] = rec.mark()
    page.evaluate(RALLY_BOT, {'plan': ['p', 'p', 'p', 'p', 'p', 'p']})
    page.wait_for_timeout(9000); m['end'] = rec.mark()
    return m

def promo(page, rec):
    page.evaluate("() => { const {G,Events}=window.__cbs; G.S.week=40; Events.pick=()=>null; G.startWeek(); }"); page.wait_for_timeout(900)
    rec.start(); page.wait_for_timeout(300); m = {'start': rec.mark()}
    page.evaluate("() => { window.__cbs.Career.promote(); }")
    page.wait_for_function("() => document.querySelectorAll('.ov').length", timeout=15000); m['shown'] = rec.mark()
    page.wait_for_timeout(4500); m['end'] = rec.mark()
    return m

which = sys.argv[1:] or ['konvoy', 'card', 'rally', 'promo']
if 'konvoy' in which:
    for k in range(3): session(f'konvoy_{k}', konvoy, tier=3)
if 'card' in which: session('card_parrot', card('parrot', 1), tier=1, small=True)
if 'rally' in which: session('rally_ok', rally, tier=2)
if 'promo' in which: session('promo_top', promo, tier=4, small=True)
