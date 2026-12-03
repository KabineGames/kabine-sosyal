"""K1 'Ehliyetten 3 kez kaldı' — 12 saniyede sıfırdan devlet başkanlığına.
Kullanım: python3 make_k1.py [A|B]  → cikti/v3/k1_<A|B>.mp4
Kaynak: rec/rec_k1.py + rec/rec_ladder.py kayıtları (rec/v3/), ses: sfx/vo_k1_1.wav, vo_k1_2.wav (vidIQ, Adam TR).
"""
import sys, json, pathlib, shutil
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from PIL import Image, ImageDraw, ImageFont
from engine import render, W, H

EDIT = pathlib.Path(__file__).parent
REC = EDIT.parent
ROOT = REC.parent
V3 = REC / 'v3'
import os
LANG = os.environ.get('KLANG', 'tr'); SUF = '' if LANG == 'tr' else '_' + LANG
T = {'tr': dict(h1='EHLİYETTEN', h2='3 KEZ KALDI.', sub='ŞİMDİ BİR KONVOYU VAR.', kaza='KAZA!', top='DEVLET BAŞKANI',
               pill='ÜCRETSİZ MOBİL OYUN', link='OYUN LİNKİ PROFİLDE', a1='SIFIRDAN', a2='DEVLET BAŞKANLIĞINA', b='ÜLKEYİ SEN YÖNET',
               chip=(326, 620, 600, 690), tapy=1396),
     'pt': dict(h1='REPROVOU 3 VEZES', h2='NA AUTOESCOLA.', sub='AGORA ELE TEM UM COMBOIO.', kaza='BATIDA!', top='PRESIDENTE',
               pill='JOGO GRÁTIS DE CELULAR', link='LINK NO PERFIL', a1='DE ZÉ-NINGUÉM', a2='A PRESIDENTE', b='GOVERNE O PAÍS',
               chip=(330, 600, 690, 682), tapy=1431)}[LANG]
GF = EDIT / 'gfx' / ('k1' + SUF); GF.mkdir(parents=True, exist_ok=True)
OUT = ROOT / 'cikti' / 'v3'; OUT.mkdir(parents=True, exist_ok=True)
FONTS = ROOT / 'fonts' / 'gf' / 'ofl'
ANTON = str(FONTS / 'anton' / 'Anton-Regular.ttf')
PIXEL = str(next((FONTS / 'pixelifysans').glob('PixelifySans*.ttf')))
YEL, RED, INK = (245, 184, 61), (214, 48, 49), (10, 12, 22)


def text_png(name, txt, font, size, fill=(255, 255, 255), stroke=12, stroke_fill=INK, shadow=8, track=0, wght=None):
    f = ImageFont.truetype(font, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = d0.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + shadow + 20, bb[3] - bb[1] + shadow + 20
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = 10 - bb[0], 10 - bb[1]
    if shadow: d.text((ox + shadow, oy + shadow), txt, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
    d.text((ox, oy), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    p = GF / f'{name}.png'; im.save(p); return str(p)


def banner_png(name, txt, size=88, pad=(46, 26), bg=RED):
    f = ImageFont.truetype(ANTON, int(size * 1.05))
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); bb = d0.textbbox((0, 0), txt, font=f)
    w, h = bb[2] - bb[0] + pad[0] * 2, bb[3] - bb[1] + pad[1] * 2
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((12, 12, w + 11, h + 11), fill=(0, 0, 0, 150))          # pixel shadow
    d.rectangle((0, 0, w - 1, h - 1), fill=bg)
    d.rectangle((0, 0, w - 1, 5), fill=tuple(min(255, c + 40) for c in bg))  # top highlight
    d.text((pad[0] - bb[0], pad[1] - bb[1]), txt, font=f, fill=(255, 255, 255))
    p = GF / f'{name}.png'; im.save(p); return str(p)


def ring_png():
    im = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((14, 14, 206, 206), outline=(255, 255, 255, 235), width=14)
    d.ellipse((78, 78, 142, 142), fill=(255, 255, 255, 200))
    p = GF / 'tap.png'; im.save(p); return str(p)


def icon_png():
    im = Image.open(ROOT / 'kit' / 'img' / 'icon-512.png').convert('RGBA').resize((300, 300), Image.NEAREST)
    out = Image.new('RGBA', (324, 324), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rectangle((14, 14, 323, 323), fill=(0, 0, 0, 150)); out.paste(im, (0, 0), im)
    p = GF / 'icon.png'; out.save(p); return str(p)


def ladder_source():
    """Basamak ekran görüntülerinden sahte screencast kaynağı (her basamak 1 sn)."""
    d = V3 / ('ladder_src' + SUF); d.mkdir(exist_ok=True)
    frames = []
    for t in range(6):
        im = Image.open(V3 / ('ladder_devlet' + SUF) / f'tier{t}.png').convert('RGB')
        bg = im.getpixel((1000, 560)); dr = ImageDraw.Draw(im); dr.rectangle(T['chip'], fill=bg)
        dr.rectangle((0, 1640, 1080, 1760), fill=im.getpixel((540, 1600)))
        im.save(d / f'f{t:05d}.jpg', quality=95)
        frames.append([100.0 + t, f'f{t:05d}.jpg'])
    (d / 'frames.json').write_text(json.dumps({'t0': 100.0, 'frames': frames}))
    return str(d)


def build(variant):
    hook1 = text_png('hook1', T['h1'], ANTON, 168)
    hook2 = text_png('hook2', T['h2'], ANTON, 168, fill=YEL)
    sub2 = text_png('sub2', T['sub'], ANTON, 96)
    logo = text_png('logo', 'KABİNE', PIXEL, 210, fill=YEL, stroke=10, shadow=12, wght=700)
    handle = text_png('handle', '@kabinegame', PIXEL, 60, stroke=5, shadow=4, wght=600)
    kaza = banner_png('kaza', T['kaza'], size=80)
    dbig = text_png('dbig', T['top'], ANTON, 132, fill=YEL)
    pill = banner_png('pill', T['pill'], size=54, pad=(32, 20), bg=(40, 110, 220))
    link = text_png('link', T['link'], ANTON, 64, stroke=7, shadow=5)
    tap = ring_png(); icon = icon_png(); lad = ladder_source()
    if variant == 'A':
        slog = [(banner_png('sA1', T['a1'], size=72), 1050), (banner_png('sA2', T['a2'], size=58 if LANG == 'tr' else 72), 1160)]
    else:
        slog = [(banner_png('sB1', T['b'], size=70), 1110)]

    K = str(V3 / 'konvoy_0'); C = str(V3 / ('card_parrot' + SUF)); P = str(V3 / ('promo_top' + SUF))
    sh = []
    # 1) KANCA — konvoy kazası (kaza 9.23)
    sh.append(dict(src=K, dur=1.7, time=[(0, 9.08), (0.15, 9.23), (0.8, 9.4), (1.7, 10.2)],
        cam=[(0, 1.7, 720, 1360), (0.15, 1.9, 750, 1420), (1.7, 1.75, 730, 1380)],
        fx=[('flash', 0.15, 0.12, 0.85), ('shake', 0.15, 30, 0.45), ('punch', 0.15, 0.08, 0.3), ('chroma', 0.15, 0.3, 4)],
        ov=[dict(img=hook1, u0=0.0, u1=1.7, x=455, y=460, anim='words', step=0.08, rot=-2, scale=0.92),
            dict(img=hook2, u0=0.12, u1=1.7, x=455, y=655, anim='words', step=0.1, rot=-2, scale=0.92),
            dict(img=kaza, u0=0.17, u1=1.7, x=690, y=1180, anim='slam', rot=8, wobble=1.0, scale=0.9)],
        sfx=[('whoosh', 0.0, 0.5), ('error', 0.15, 0.9), ('scratch', 0.1, 0.5), ('impact', 0.15, 1.0), ('thud', 0.2, 0.8), ('vo_k1_1' + SUF, 0.3, 1.35)]))
    # 2) OYUN ANLATIMI — kriz kartı + dokunuş (tık 2.02)
    sh.append(dict(src=C, dur=1.6, time=[(0, 1.1), (0.7, 1.95), (0.8, 2.04), (1.6, 3.3)],
        cam=[(0, 1.1, 540, 1120), (0.8, 1.14, 540, 1140), (1.6, 1.16, 540, 1080)], whip_in=0.1,
        fx=[('punch', 1.3, 0.05, 0.2)],
        ov=[dict(img=tap, u0=0.62, u1=0.86, x=540, y=T['tapy'], anim='pop', out='shrink', scale=0.8)],
        sfx=[('paper', 0.05, 0.7), ('tap', 0.8, 1.0), ('good', 0.97, 0.6)]))
    # 3) MERDİVEN — 1'den 6'ya
    steps = 2.0
    sh.append(dict(src=lad, dur=steps, time=[(0, 0.0)] + [(0.15 + 0.33 * k, float(k)) for k in range(6)] + [(steps, 5.0)],
        cam=[(0, 1.1, 540, 1150), (steps, 1.16, 540, 1170)], whip_in=0.1,
        fx=[('punch', 0.15 + 0.33 * k, 0.03 + 0.01 * k, 0.16) for k in range(1, 6)],
        sfx=[('level' if k < 5 else 'achieve', 0.15 + 0.33 * k, 0.55 + 0.08 * k) for k in range(1, 6)] + [('whoosh', 0.0, 0.4)]))
    # 4) TERFİ — Devlet Başkanı
    sh.append(dict(src=P, dur=2.0, time=[(0, 0.4), (2.0, 3.0)],
        cam=[(0, 1.02, 540, 960), (2.0, 1.07, 540, 980)], whip_in=0.1,
        fx=[('flash', 0.0, 0.12, 0.7), ('punch', 0.2, 0.05, 0.25)],
        ov=[dict(img=dbig, u0=0.2, u1=2.0, x=455, y=470, anim='slam', rot=-2, scale=0.92)],
        sfx=[('fanfare', 0.0, 0.8), ('cheer', 0.1, 0.7), ('applause', 0.5, 0.6)]))
    # 5) VURUCU — polis eskortlu konvoy (eskort 19.75)
    sh.append(dict(src=K, dur=1.9, time=[(0, 20.85), (1.9, 21.3)],
        cam=[(0, 1.6, 560, 1320), (1.9, 1.35, 560, 1220)], whip_in=0.1,
        ov=[dict(img=sub2, u0=0.1, u1=1.9, x=455, y=560, anim='words', step=0.09, rot=-2, scale=0.84)],
        sfx=[('vo_k1_2' + SUF, 0.1, 1.35), ('whoosh', 0.0, 0.4)]))
    # 6) BİTİŞ KARTI — oyunun son karesi kararır, kimlik
    ov = [dict(img=icon, u0=0.0, u1=9, x=500, y=540, anim='drop', scale=0.85),
          dict(img=logo, u0=0.15, u1=9, x=500, y=800, anim='slam', scale=0.85)]
    for i, (img, y) in enumerate(slog):
        ov.append(dict(img=img, u0=0.25 + 0.08 * i, u1=9, x=478, y=y - 50, anim='pop', rot=-2))
    ov.append(dict(img=pill, u0=0.4, u1=9, x=500, y=1265, anim='pop', pulse=True))
    ov.append(dict(img=link, u0=0.5, u1=9, x=500, y=1370, anim='fade', scale=1.0))
    sh.append(dict(src=K, dur=2.4, time=[(0, 21.3), (2.4, 21.32)], cam=[(0, 1.3, 560, 1200), (2.4, 1.38, 560, 1200)],
        fx=[('tint', 0.0, 2.4, (22, 14, 10), 0.82), ('flash', 0.0, 0.1, 0.5)], ov=ov,
        sfx=[('impact', 0.15, 0.7), ('pop', 0.35, 0.6), ('ding', 0.5, 0.5)]))
    for shot in sh:
        shot['sfx'] = [e for e in shot.get('sfx', []) if not e[0].startswith('vo_') or (REC / 'sfx' / (e[0] + '.wav')).exists()]
        for o in shot.get('ov', []):
            w = Image.open(o['img']).size[0]; o['scale'] = min(o.get('scale', 1.0), 790 / w)
    out = OUT / f'k1_{variant}{SUF}.mp4'
    total = render(sh, out)
    print(out, round(total, 2))


for v in (sys.argv[1:] or ['A', 'B']): build(v)
