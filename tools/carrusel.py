#!/usr/bin/env python3
"""Carruseles de Instagram de Terracota Suites (1080×1350, 4:5) con los dibujitos de linograbado en tonos barro.

Uso: python3 carrusel.py carrusel.json carpeta_salida/
carrusel.json = {
  "slides": [
    {"tipo": "portada", "etiqueta": "GUÍA · BULLAS", "titulo": "5 planes para\\nno hacer casi nada", "dibujo": "vasija"},
    {"tipo": "foto", "foto": 140, "titulo": "La alberca", "texto": "Agua, piedra y\\nel ruido de la cascada.", "dibujo": "cascada"},
    {"tipo": "lista", "titulo": "Qué incluye tu noche", "items": [["vino", "Botella de vino"], ["lena", "Leña para la chimenea"]]},
    {"tipo": "cierre", "titulo": "¿Te guardas el plan?", "lineas": ["Reserva directa en la web", "enlace en la bio"]}
  ]
}
Portada con foto real: añade "foto": <id> (o "imagen") a la diapositiva "portada" y sale la foto a sangre,
oscurecida, con el título en blanco encima. Úsalo a menudo para variar la cuadrícula del perfil.
"foto" = id de foto de la web (/foto/<id>); "imagen" = ruta a una imagen propia.
"dibujo" = vasija, vino, chimenea, cascada, arcos, noche, lena, banera, vela, siesta (tools/pegatinas).
Salida: 01.jpg, 02.jpg… (JPG RGB). Máximo 10 diapositivas (límite de Instagram).
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

WEB = 'https://terracota-reservas.podium-cloud.workers.dev'
W, H = 1080, 1350
BARRO, TERRA, CREMA, ARENA, TINTA = (110, 52, 32), (200, 100, 59), (243, 228, 210), (232, 210, 188), (59, 28, 16)
PEG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pegatinas')
F = {
    'serif': ['/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf', '/System/Library/Fonts/Supplemental/Georgia Italic.ttf'],
    'sansb': ['/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'],
    'sans': ['/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf', '/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf', '/System/Library/Fonts/Helvetica.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'],
}

def font(k, s):
    for c in F[k]:
        if os.path.exists(c):
            return ImageFont.truetype(c, s)
    return ImageFont.load_default()

def peg(name, size, rot=0):
    p = os.path.join(PEG, f'{name}.png')
    if not name or not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im

def disco(name, size, bg=CREMA):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, size - 1, size - 1), fill=bg + (255,))
    p = peg(name, int(size * 0.64))
    if p:
        im.alpha_composite(p, ((size - p.width) // 2, (size - p.height) // 2))
    return im

def foto(s, tmp, i):
    if s.get('imagen'):
        return Image.open(s['imagen']).convert('RGB')
    src = f'{tmp}/f{i}.jpg'
    subprocess.run(['curl', '-sfL', '-A', 'Mozilla/5.0 (Terracota carrusel)', '-o', src, f"{WEB}/foto/{s['foto']}"], check=True)
    return Image.open(src).convert('RGB')

def fill(im, tw, th):
    w, h = im.size; k = max(tw / w, th / h)
    im = im.resize((int(w * k) + 1, int(h * k) + 1), Image.LANCZOS); w, h = im.size
    return im.crop(((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th))

def lines(d, x, y, text, f, fill_, gap, anchor='la'):
    for j, l in enumerate(text.split('\n')):
        d.text((x, y + j * gap), l, font=f, fill=fill_, anchor=anchor)

def numero(d, i, n, color):
    d.text((W - 70, H - 64), f'{i}/{n}', font=font('sansb', 26), fill=color, anchor='rm')

def portada_foto(s, i, n, tmp):
    im = fill(foto(s, tmp, i), W, H).convert('RGBA')
    sh = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sh)
    for y in range(H):
        k = max(0.0, 1 - abs(y - 720) / 560)
        ds.line((0, y, W, y), fill=int(60 + 130 * k))
    im = Image.composite(Image.new('RGBA', (W, H), (25, 14, 8, 255)), im, sh)
    d = ImageDraw.Draw(im)
    st = disco(s.get('dibujo'), 170) if s.get('dibujo') else None
    if st: im.alpha_composite(st, ((W - st.width) // 2, 410))
    d.text((W // 2, 640), s.get('etiqueta', 'TERRACOTA SUITES'), font=font('sansb', 32), fill=(245, 205, 175), anchor='mm')
    for j, l in enumerate(s['titulo'].split('\n')):
        d.text((W // 2, 760 + j * 104), l, font=font('serif', 88), fill=CREMA, anchor='mm', stroke_width=2, stroke_fill=(30, 15, 8))
    d.text((W // 2 - 30, H - 110), 'desliza', font=font('sans', 30), fill=CREMA, anchor='mm')
    ax = W // 2 + 40; d.line((ax, H - 110, ax + 44, H - 110), fill=CREMA, width=3)
    d.line((ax + 32, H - 120, ax + 44, H - 110, ax + 32, H - 100), fill=CREMA, width=3)
    return im.convert('RGB')

def portada(s, i, n):
    im = Image.new('RGB', (W, H), BARRO); d = ImageDraw.Draw(im)
    for k in range(0, W, 36):  # bandas finas tipo grabado
        d.line((k, 0, k, 40), fill=TERRA, width=6); d.line((k, H - 40, k, H), fill=TERRA, width=6)
    dc = disco(s.get('dibujo', 'vasija'), 340); im.paste(dc, ((W - 340) // 2, 230), dc)
    d.text((W // 2, 650), s.get('etiqueta', 'TERRACOTA SUITES'), font=font('sansb', 32), fill=(240, 190, 160), anchor='mm')
    t = s['titulo'].split('\n')
    for j, l in enumerate(t):
        d.text((W // 2, 760 + j * 104), l, font=font('serif', 88), fill=CREMA, anchor='mm')
    d.text((W // 2 - 30, H - 110), 'desliza', font=font('sans', 30), fill=CREMA, anchor='mm')
    ax = W // 2 + 40; d.line((ax, H - 110, ax + 44, H - 110), fill=CREMA, width=3)
    d.line((ax + 32, H - 120, ax + 44, H - 110, ax + 32, H - 100), fill=CREMA, width=3)
    return im

def diapo_foto(s, i, n, tmp):
    im = Image.new('RGB', (W, H), CREMA); d = ImageDraw.Draw(im)
    im.paste(fill(foto(s, tmp, i), W, 860), (0, 0))
    d.rectangle((0, 860, W, 872), fill=TERRA)
    d.text((80, 930), f'{i - 1:02d}', font=font('sansb', 40), fill=TERRA)
    d.text((80, 990), s.get('titulo', ''), font=font('serif', 70), fill=TINTA)
    lines(d, 80, 1095, s.get('texto', ''), font('sans', 36), BARRO, 52)
    st = peg(s.get('dibujo'), 230, -8 if i % 2 else 8)
    if st:
        im.paste(st, (W - st.width - 40, 860 - st.height // 2 - 20), st)
    numero(d, i, n, BARRO)
    return im

def lista(s, i, n):
    im = Image.new('RGB', (W, H), ARENA); d = ImageDraw.Draw(im)
    lines(d, 80, 120, s.get('titulo', ''), font('serif', 76), TINTA, 92)
    y = 120 + 92 * (s.get('titulo', '').count('\n') + 1) + 60
    items = s.get('items', [])[:6]
    step = min(150, (H - 120 - y) // max(1, len(items)))
    for k, (dib, txt) in enumerate(items):
        dc = disco(dib, 112); im.paste(dc, (80, y + k * step), dc)
        lines(d, 230, y + k * step + 56, txt, font('sans', 38), TINTA, 48, anchor='lm')
    numero(d, i, n, BARRO)
    return im

def cierre(s, i, n):
    im = Image.new('RGB', (W, H), TERRA); d = ImageDraw.Draw(im)
    se = peg('sello', 380); im.paste(se, ((W - 380) // 2, 200), se)
    lines(d, W // 2, 700, s.get('titulo', '¿Te guardas el plan?'), font('serif', 80), CREMA, 96, anchor='mm')
    y = 700 + 96 * (s.get('titulo', '').count('\n') + 1) + 30
    for j, l in enumerate(s.get('lineas', [])):
        d.text((W // 2, y + j * 62), l, font=font('sansb' if j == 0 else 'sans', 36), fill=CREMA if j == 0 else (255, 232, 214), anchor='mm')
    return im

def main(spec, out):
    sl = json.load(open(spec, encoding='utf-8'))['slides'][:10]
    os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(); n = len(sl)
    for i, s in enumerate(sl, 1):
        t = s.get('tipo', 'foto')
        im = (portada_foto(s, i, n, tmp) if (s.get('foto') or s.get('imagen')) else portada(s, i, n)) if t == 'portada' else lista(s, i, n) if t == 'lista' else cierre(s, i, n) if t == 'cierre' else diapo_foto(s, i, n, tmp)
        im.convert('RGB').save(f'{out}/{i:02d}.jpg', quality=88)
    print(out, n, 'diapositivas')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
