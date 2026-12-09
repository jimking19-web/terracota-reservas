#!/usr/bin/env python3
"""Dibujitos de Terracota (estilo linograbado en tonos barro).
Uso: python3 pegatinas.py  -> crea pegatinas/<nombre>.svg y .png (fondo transparente, 600 px).
Necesita rsvg-convert (librsvg) para los PNG."""
import os, subprocess
INK, TERRA, CREMA = '#6E3420', '#C8643B', '#F3E4D2'
M = {
'vasija': f'<path d="M40 12 h20 v6 c0 4 4 6 8 10 c12 12 14 30 8 44 c-6 14 -16 18 -26 18 s-20 -4 -26 -18 c-6 -14 -4 -32 8 -44 c4 -4 8 -6 8 -10z" fill="{INK}"/><path d="M30 46 c12 6 28 6 40 0 M28 58 c14 6 30 6 44 0" fill="none" stroke="{CREMA}" stroke-width="3"/><circle cx="50" cy="70" r="5" fill="{TERRA}"/>',
'vino': f'<path d="M30 12 h40 c2 22 -6 36 -20 38 c-14 -2 -22 -16 -20 -38z" fill="{INK}"/><path d="M33 28 h34 c-2 10 -8 17 -17 18 c-9 -1 -15 -8 -17 -18z" fill="{TERRA}"/><rect x="47" y="48" width="6" height="30" fill="{INK}"/><rect x="32" y="78" width="36" height="7" rx="2" fill="{INK}"/>',
'chimenea': f'<path d="M50 90 c-20 0 -28 -14 -26 -28 c2 -14 14 -18 12 -34 c12 6 18 16 16 26 c6 -4 8 -12 6 -22 c14 10 22 24 18 40 c-3 12 -10 18 -26 18z" fill="{INK}"/><path d="M50 86 c-8 0 -12 -6 -10 -13 c2 -7 7 -7 9 -15 c7 6 10 13 8 20 c-1 5 -3 8 -7 8z" fill="{TERRA}"/>',
'cascada': f'<rect x="16" y="14" width="68" height="10" fill="{INK}"/><path d="M22 24 h56 v52 h-56z" fill="{INK}"/><path d="M30 26 v46 M42 26 v46 M54 26 v46 M66 26 v46" stroke="{CREMA}" stroke-width="3"/><path d="M12 84 c10 -6 16 6 26 0 s16 6 26 0 s16 6 26 0" fill="none" stroke="{TERRA}" stroke-width="5"/>',
'arcos': f'<path d="M14 90 V46 c0 -22 16 -36 36 -36 s36 14 36 36 V90 H66 V52 c0 -10 -6 -18 -16 -18 s-16 8 -16 18 V90z" fill="{INK}"/><path d="M20 60 h10 M20 72 h10 M70 60 h10 M70 72 h10 M42 22 l4 8 M58 22 l-4 8" stroke="{CREMA}" stroke-width="3"/><circle cx="50" cy="76" r="7" fill="{TERRA}"/>',
'noche': f'<circle cx="50" cy="50" r="40" fill="{INK}"/><path d="M58 22 c-16 6 -22 24 -16 38 c5 12 18 18 30 16 c-10 12 -32 10 -40 -8 c-8 -20 6 -44 26 -46z" fill="{CREMA}"/><circle cx="70" cy="34" r="4" fill="{TERRA}"/><circle cx="76" cy="52" r="2.5" fill="{TERRA}"/>',
'lena': f'<path d="M10 66 l64 -24 l8 14 l-64 24z" fill="{INK}"/><path d="M18 82 l64 -24 l6 12 l-64 24z" fill="{INK}"/><ellipse cx="80" cy="49" rx="7" ry="8" fill="{TERRA}"/><ellipse cx="86" cy="64" rx="6" ry="7" fill="{TERRA}"/><path d="M26 36 c6 -12 14 -16 22 -14 c-4 6 -2 12 4 14 c-8 6 -20 6 -26 0z" fill="{TERRA}"/>',
'banera': f'<path d="M8 44 h84 v6 c0 18 -14 28 -30 28 h-24 c-16 0 -30 -10 -30 -28z" fill="{INK}"/><path d="M22 78 l-6 12 M78 78 l6 12" stroke="{INK}" stroke-width="6" stroke-linecap="round"/><path d="M18 38 c6 -4 10 -2 14 0 M44 34 c6 -4 10 -2 14 0" fill="none" stroke="{TERRA}" stroke-width="4" stroke-linecap="round"/><circle cx="72" cy="30" r="5" fill="{TERRA}"/><circle cx="82" cy="20" r="3" fill="{TERRA}"/><path d="M16 54 h68" stroke="{CREMA}" stroke-width="3"/>',
'vela': f'<rect x="36" y="42" width="28" height="44" rx="3" fill="{INK}"/><path d="M50 12 c8 10 10 18 4 24 c-3 3 -8 3 -10 0 c-5 -6 -2 -14 6 -24z" fill="{TERRA}"/><path d="M50 36 v6" stroke="{INK}" stroke-width="3"/><path d="M42 52 c4 2 4 8 0 12" fill="none" stroke="{CREMA}" stroke-width="3"/><rect x="26" y="86" width="48" height="6" rx="3" fill="{INK}"/>',
'siesta': f'<path d="M8 40 c20 30 64 30 84 0" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/><path d="M8 40 l-2 -18 M92 40 l2 -18" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><path d="M58 22 h12 l-12 12 h12 M74 8 h8 l-8 8 h8" fill="none" stroke="{TERRA}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><path d="M24 52 c16 10 36 10 52 0" stroke="{CREMA}" stroke-width="3" fill="none"/>',
}
NOMBRES = {'vasija':'La vasija','vino':'El vino','chimenea':'La chimenea','cascada':'La cascada','arcos':'Los arcos','noche':'Noche','lena':'La leña','banera':'La bañera','vela':'Las velas','siesta':'La siesta'}

def svg(k, size=600):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 100 100">{M[k]}</svg>'

def sello(size=600, font='Space Grotesk, DejaVu Sans, sans-serif'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 120 120">'
            f'<circle cx="60" cy="60" r="57" fill="{CREMA}"/><circle cx="60" cy="60" r="56" fill="none" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="60" cy="60" r="44" fill="none" stroke="{TERRA}" stroke-width="1.5" stroke-dasharray="2 4"/>'
            f'<defs><path id="arc" d="M60 60 m-50 0 a50 50 0 1 1 100 0 a50 50 0 1 1 -100 0"/></defs>'
            f'<text font-size="11" letter-spacing="3" fill="{INK}" font-weight="700" font-family="{font}"><textPath href="#arc" startOffset="2%">TERRACOTA SUITES · BULLAS · MURCIA ·</textPath></text>'
            f'<g transform="translate(36 34) scale(0.48)">{M["vasija"]}</g></svg>')

def sello_png(vasija_png, out, S=600):
    # El texto curvo se dibuja con Pillow (librsvg no pinta bien textPath)
    import math
    from PIL import Image, ImageDraw, ImageFont
    hx = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    d.ellipse((4, 4, S - 4, S - 4), fill=hx(CREMA), outline=hx(INK), width=14)
    r2 = S * 0.36
    for a in range(0, 360, 6):
        x, y = c + r2 * math.cos(math.radians(a)), c + r2 * math.sin(math.radians(a))
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=hx(TERRA))
    f = None
    for path in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(path): f = ImageFont.truetype(path, int(S * 0.062)); break
    txt = 'TERRACOTA SUITES · BULLAS · MURCIA · '
    rt = S * 0.425; step = 360 / len(txt)
    for i, ch in enumerate(txt):
        ang = -90 + i * step
        g = Image.new('RGBA', (80, 80), (0, 0, 0, 0)); ImageDraw.Draw(g).text((40, 40), ch, font=f, fill=hx(INK), anchor='mm')
        g = g.rotate(-(ang + 90), resample=Image.BICUBIC)
        x, y = c + rt * math.cos(math.radians(ang)), c + rt * math.sin(math.radians(ang))
        im.alpha_composite(g, (int(x - 40), int(y - 40)))
    v = Image.open(vasija_png).convert('RGBA').resize((int(S * 0.5),) * 2)
    im.alpha_composite(v, (int(c - S * 0.25), int(c - S * 0.27)))
    im.save(out)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pegatinas'); os.makedirs(out, exist_ok=True)
    items = {k: svg(k) for k in M}; items['sello'] = sello()
    for k, s in items.items():
        open(f'{out}/{k}.svg', 'w').write(s)
        if k != 'sello':
            subprocess.run(['rsvg-convert', '-w', '600', '-h', '600', '-o', f'{out}/{k}.png', f'{out}/{k}.svg'], check=True)
    sello_png(f'{out}/vasija.png', f'{out}/sello.png')
    print('ok', len(items))
