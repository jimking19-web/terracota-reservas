#!/usr/bin/env python3
"""Reels verticales de Terracota Suites (1080×1920) con varios diseños y músicas, para ir alternando.

Uso: python3 reel_promo.py reel.json salida.mp4
reel.json = {
  "estilo": "terracota" | "postal" | "marco",
  "musica": "calma" | "campanas" | "guitarra" | "piano",
  "portada": ["TEXTO PEQUEÑO", "Línea grande", "Otra línea grande"],
  "etiqueta": "TEXTO PEQUEÑO SOBRE CADA PASO ({i} = número de paso)",
  "pasos": [{"foto": 103, "texto": "Frase corta.\\nSegunda línea."},          # foto de la web (/foto/<id>)
            {"imagen": "/ruta/vale.png", "texto": "…"}],                     # o una imagen propia (p. ej. el vale)
  "cierre": ["Línea grande", "línea", "LÍNEA EN NEGRITA", "…"],
  "dibujo": "chimenea",                                                       # opcional, ver abajo
  "portada_foto": 140                                                         # opcional: portada con FOTO REAL a sangre
}
"portada_foto" (opcional) = id de foto de la web (o ruta a una imagen): la portada pasa a ser esa foto real a
sangre, oscurecida en el centro, con el texto de "portada" en blanco encima (sin círculo de dibujito). Úsala
a menudo para que la cuadrícula del perfil no sea siempre de tarjetas de color.
"dibujo" (opcional, recomendado) = dibujito de tools/pegatinas: vasija, vino, chimenea, cascada, arcos,
noche, lena, banera, vela, siesta. El del reel sale en la portada (en un círculo) y cada paso puede
llevar el suyo ("dibujo" dentro del paso; si no, usa el del reel). El cierre lleva el sello.
Diseños:
  terracota · portada y cierre en barro; foto a sangre con tarjeta crema ARRIBA.
  postal    · portada y cierre oscuros; foto a sangre con degradado y texto grande blanco arriba.
  marco     · fondo crema; foto enmarcada (tipo polaroid) y el texto debajo, dentro del marco.
Todo el texto queda en la zona segura (y 300–1300, x 90–940): no lo tapan los botones ni el pie de
Instagram y no se corta en la cuadrícula del perfil. Al subirlo, elige SIEMPRE el formato «Original».
Música generada aquí mismo (sin derechos). Resultado < 3,8 MB.
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WEB = 'https://terracota-reservas.podium-cloud.workers.dev'
W, H, D, FPS = 1080, 1920, 3.0, 30
TERRA, PAPER, INK, NIGHT = (168, 74, 46), (244, 236, 222), (40, 32, 28), (33, 27, 24)
F = {
    'mono': ['/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf', '/System/Library/Fonts/Courier.ttc'],
    'monob': ['/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf', '/System/Library/Fonts/Courier.ttc'],
    'serif': ['/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf', '/System/Library/Fonts/Supplemental/Georgia Italic.ttf'],
    'serifr': ['/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf', '/System/Library/Fonts/Supplemental/Georgia.ttf'],
    'sans': ['/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf', '/System/Library/Fonts/Helvetica.ttc'],
    'sansb': ['/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/System/Library/Fonts/Helvetica.ttc'],
}


def font(kind, size):
    for c in F[kind]:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


PEG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pegatinas')


def peg(name, size, angle=0):
    path = os.path.join(PEG, f'{name}.png') if name else ''
    if not name or not os.path.exists(path):
        return None
    im = Image.open(path).convert('RGBA').resize((size, size), Image.LANCZOS)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else im


def disco(name, size, color=PAPER):
    """Dibujito dentro de un círculo, para portadas de color."""
    p = peg(name, int(size * 0.66))
    if not p:
        return None
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, size - 1, size - 1), fill=color + (255,))
    im.alpha_composite(p, ((size - p.width) // 2, (size - p.height) // 2))
    return im


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def load(paso, tmp, i):
    if paso.get('imagen'):
        return Image.open(paso['imagen']).convert('RGB')
    src = f'{tmp}/f{i}.jpg'
    run(['curl', '-sfL', '-A', 'Mozilla/5.0 (Terracota reel)', '-o', src, f"{WEB}/foto/{paso['foto']}"])
    return Image.open(src).convert('RGB')


def fill(im, tw, th):
    w, h = im.size; s = max(tw / w, th / h)
    im = im.resize((int(w * s) + 1, int(h * s) + 1), Image.LANCZOS); w, h = im.size
    return im.crop(((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th))


def fit(im, tw, th):
    w, h = im.size; s = min(tw / w, th / h)
    return im.resize((int(w * s), int(h * s)), Image.LANCZOS)


def text_block(d, x, y, lines, fnt, fill_, spacing, anchor='la'):
    for j, l in enumerate(lines):
        d.text((x, y + j * spacing), l, font=fnt, fill=fill_, anchor=anchor)


# ---------- tarjetas de portada y cierre ----------
def card(style, lines, closing=False, dibujo=None):
    bg, fg, accent = {'terracota': (TERRA, PAPER, PAPER), 'postal': (NIGHT, PAPER, (214, 150, 110)), 'marco': (PAPER, INK, TERRA)}[style]
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    if style == 'marco':
        d.rectangle((70, 330, W - 70, 1290), outline=TERRA, width=4)
        d.rectangle((90, 350, W - 90, 1270), outline=TERRA, width=1)
    if style == 'postal':
        d.line((W // 2 - 60, 560, W // 2 + 60, 560), fill=accent, width=3)
    if not closing and dibujo:
        dc = disco(dibujo, 240, (255, 250, 242) if style == 'marco' else PAPER)
        if dc: im.paste(dc, (W // 2 - 120, 370), dc)
    if closing:
        se = peg('sello', 220)
        if se: im.paste(se, (W // 2 - 110, 1060), se)
    if not closing:
        small, big = lines[0], lines[1:]
        d.text((W // 2, 640), small, font=font('monob' if style != 'postal' else 'sansb', 36), fill=accent, anchor='mm')
        for j, l in enumerate(big):
            d.text((W // 2, 790 + j * 110), l, font=font('serif', 80), fill=fg, anchor='mm')
    else:
        d.text((W // 2, 640), lines[0], font=font('serif', 70), fill=fg, anchor='mm')
        for j, l in enumerate(lines[1:]):
            f = font('mono', 44) if j == 0 else font('monob' if style != 'postal' else 'sansb', 34)
            d.text((W // 2, 780 + j * 78), l, font=f, fill=fg if j == 0 else accent, anchor='mm')
    return im


def photo_card(img, lines, dibujo=None):
    """Portada con foto real a sangre y texto blanco en el centro (zona segura de la cuadrícula)."""
    im = fill(img, W, H).convert('RGBA')
    sh = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sh)
    for y in range(H):  # oscurece más la franja central donde va el texto
        k = max(0.0, 1 - abs(y - 800) / 620)
        ds.line((0, y, W, y), fill=int(70 + 120 * k))
    im = Image.composite(Image.new('RGBA', (W, H), (20, 14, 10, 255)), im, sh)
    d = ImageDraw.Draw(im)
    small, big = lines[0], lines[1:]
    st = disco(dibujo, 160) if dibujo else None
    if st: im.alpha_composite(st, (W // 2 - 80, 470))
    d.text((W // 2, 680), small, font=font('monob', 36), fill=(245, 214, 190), anchor='mm', stroke_width=1, stroke_fill=(30, 20, 15))
    for j, l in enumerate(big):
        d.text((W // 2, 810 + j * 112), l, font=font('serif', 86), fill=(255, 250, 244), anchor='mm', stroke_width=2, stroke_fill=(30, 20, 15))
    return im.convert('RGB')


# ---------- pasos ----------
def step_frames(style, img, label, texto, dibujo=None, i=1):
    """Devuelve (fondo, capa_de_texto, zoom): el fondo se anima con un zoom lento, el texto entra con fundido."""
    lines = texto.split('\n')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if style == 'terracota':
        bg = fill(img, int(W * 1.12), int(H * 1.12))
        y0 = 330; y1 = y0 + 150 + len(lines) * 64
        d.rectangle((90, y0, 940, y1), fill=PAPER + (238,))
        d.text((135, y0 + 45), label, font=font('monob', 34), fill=TERRA)
        text_block(d, 135, y0 + 118, lines, font('mono', 46), INK, 64)
        st = peg(dibujo, 200, -8 if i % 2 else 8)
        if st: ov.alpha_composite(st, (940 - st.width + 40, y1 - st.height + 60))
        return bg, ov, True
    if style == 'postal':
        bg = fill(img, int(W * 1.12), int(H * 1.12))
        grad = Image.new('L', (1, H)); grad.putdata([int(max(0, 200 * (1 - y / 1100))) for y in range(H)])
        shade = Image.new('RGBA', (W, H), (20, 14, 10, 0)); shade.putalpha(grad.resize((W, H)))
        ov = Image.alpha_composite(ov, shade); d = ImageDraw.Draw(ov)
        d.text((110, 360), label, font=font('sansb', 32), fill=(240, 200, 170))
        text_block(d, 110, 430, lines, font('serif', 76), (255, 250, 244), 100)
        st = peg(dibujo, 190, -8 if i % 2 else 8)
        if st: ov.alpha_composite(st, (100, 430 + len(lines) * 100 + 20))
        return bg, ov, True
    # marco: fondo crema fijo, foto enmarcada, texto bajo la foto (todo dentro de la zona segura)
    base = Image.new('RGB', (W, H), PAPER)
    px0, py0, pw, ph = 120, 300, 840, 760
    pic = fit(img, pw, ph) if img.width > img.height * 1.05 else fill(img, pw, ph)
    frame = Image.new('RGB', (pw + 40, ph + 40), (255, 252, 246))
    frame.paste(pic, (20 + (pw - pic.width) // 2, 20 + (ph - pic.height) // 2))
    sh = Image.new('RGBA', (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 40, pw + 50, ph + 60), fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    base.paste(sh, (px0 - 40, py0 - 30), sh); base.paste(frame, (px0 - 20, py0 - 20))
    st = peg(dibujo, 190, -8 if i % 2 else 8)
    if st: ov.alpha_composite(st, (px0 + pw - st.width + 50, py0 + ph - st.height + 50))
    d.text((W // 2, 1125), label, font=font('monob', 30), fill=TERRA, anchor='mm')
    for j, l in enumerate(lines):
        d.text((W // 2, 1195 + j * 70), l, font=font('serif', 56), fill=INK, anchor='mm')
    return base, ov, False


# ---------- música ----------
SR = 44100
NOTE = lambda n: 440.0 * 2 ** ((n - 69) / 12)


def voice(kind, f, dur):
    t = np.arange(int(SR * dur)) / SR
    if kind == 'pad':
        env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6).clip(0)
        return env * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t))
    if kind == 'bell':
        env = np.exp(-3.2 * t)
        return env * (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-4 * t) + 0.25 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-7 * t))
    if kind == 'pluck':
        env = np.exp(-4.5 * t) * np.minimum(1, t / 0.004)
        return env * sum(np.sin(2 * np.pi * k * f * t) / k ** 1.4 for k in range(1, 7))
    if kind == 'piano':
        env = np.exp(-2.2 * t) * np.minimum(1, t / 0.008)
        return env * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-1.5 * t) + 0.2 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-3 * t))
    raise ValueError(kind)


def add(buf, sig, at):
    i = int(at * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[:j - i]


def music(preset, dur, path):
    buf = np.zeros(int(SR * (dur + 2)))
    if preset == 'calma':        # acordes largos La m – Fa – Do – Sol
        prog, beat = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]], 3.75
        k = 0; t = 0.0
        while t < dur:
            for n in prog[k % 4]: add(buf, 0.12 * voice('pad', NOTE(n), beat + 0.5), t)
            add(buf, 0.05 * voice('bell', NOTE(prog[k % 4][2] + 12), 2.5), t + beat / 2); t += beat; k += 1
    elif preset == 'campanas':   # arpegios de celesta en Do mayor, alegres (Navidad)
        prog, step = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]], 0.3
        t = 0.0; k = 0
        while t < dur:
            ch = prog[(k // 8) % 4]; n = ch[[0, 1, 2, 3, 2, 1, 2, 3][k % 8]] + 12
            add(buf, 0.16 * voice('bell', NOTE(n), 2.0), t)
            if k % 8 == 0:
                for b in ch[:3]: add(buf, 0.07 * voice('pad', NOTE(b - 12), 2.6), t)
            t += step; k += 1
    elif preset == 'guitarra':   # punteo cálido en Re mayor
        prog, step = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]], 0.36
        t = 0.0; k = 0
        while t < dur:
            ch = prog[(k // 8) % 4]; n = ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]]
            add(buf, 0.14 * voice('pluck', NOTE(n), 1.6), t); t += step; k += 1
    elif preset == 'piano':      # piano lento en Fa mayor con melodía sencilla
        prog = [[53, 57, 60], [50, 53, 57], [46, 50, 53], [48, 52, 55]]
        mel = [72, 69, 70, 67, 69, 65, 67, 64]
        t = 0.0; k = 0
        while t < dur:
            for n in prog[k % 4]: add(buf, 0.09 * voice('piano', NOTE(n), 3.2), t)
            add(buf, 0.11 * voice('piano', NOTE(mel[(2 * k) % 8]), 2.0), t + 0.05)
            add(buf, 0.10 * voice('piano', NOTE(mel[(2 * k + 1) % 8]), 2.0), t + 1.5)
            t += 3.0; k += 1
    else:
        raise ValueError(f'música desconocida: {preset}')
    # eco suave y fundidos
    echo = np.zeros_like(buf); dly = int(0.24 * SR); echo[dly:] = buf[:-dly] * 0.3
    buf = (buf + echo)[:int(SR * dur)]
    fade = int(SR * 1.5); buf[:int(SR * 0.6)] *= np.linspace(0, 1, int(SR * 0.6)); buf[-fade:] *= np.linspace(1, 0, fade)
    buf = buf / (np.abs(buf).max() + 1e-9) * 0.6
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())


# ---------- montaje ----------
def still(png, secs, out, fade_in=False, fade_out=False):
    vf = []
    if fade_in: vf.append('fade=in:st=0:d=0.4')
    if fade_out: vf.append(f'fade=out:st={secs - 0.3}:d=0.3')
    vf.append('format=yuv420p')
    run(['ffmpeg', '-y', '-loop', '1', '-t', str(secs), '-i', png, '-vf', ','.join(vf), '-r', str(FPS), '-c:v', 'libx264', '-crf', '27', out])


def main(spec_path, out):
    spec = json.load(open(spec_path, encoding='utf-8'))
    style = spec.get('estilo', 'terracota'); preset = spec.get('musica', 'calma')
    assert style in ('terracota', 'postal', 'marco'), style
    tmp = tempfile.mkdtemp(); clips = []
    pf = spec.get('portada_foto')
    cover = photo_card(load({'imagen': pf} if isinstance(pf, str) else {'foto': pf}, tmp, 0), spec['portada'], spec.get('dibujo')) if pf else card(style, spec['portada'], dibujo=spec.get('dibujo'))
    cover.save(f'{tmp}/portada.png'); still(f'{tmp}/portada.png', 2.4, f'{tmp}/c00.mp4', fade_out=True); clips.append(f'{tmp}/c00.mp4')
    for i, paso in enumerate(spec['pasos'], 1):
        label = spec.get('etiqueta', 'TERRACOTA SUITES').replace('{i}', str(i))
        bg, ov, moving = step_frames(style, load(paso, tmp, i), label, paso['texto'], paso.get('dibujo') or spec.get('dibujo'), i)
        bg.save(f'{tmp}/bg{i}.png'); ov.save(f'{tmp}/ov{i}.png')
        zoom = ("1+0.0009*on" if i % 2 else "1.12-0.0009*on") if moving else "1"
        scale = f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}" if moving else f"fps={FPS}"
        run(['ffmpeg', '-y', '-loop', '1', '-t', str(D), '-i', f'{tmp}/bg{i}.png', '-loop', '1', '-t', str(D), '-i', f'{tmp}/ov{i}.png',
             '-filter_complex', f"[0]{scale},format=yuv420p[b];[1]format=rgba,fade=in:st=0.35:d=0.4:alpha=1[o];[b][o]overlay=0:0,fade=in:st=0:d=0.25,fade=out:st={D-0.25}:d=0.25",
             '-t', str(D), '-r', str(FPS), '-c:v', 'libx264', '-crf', '27', '-pix_fmt', 'yuv420p', f'{tmp}/c{i:02d}.mp4'])
        clips.append(f'{tmp}/c{i:02d}.mp4')
    card(style, spec['cierre'], closing=True, dibujo=spec.get('dibujo')).save(f'{tmp}/fin.png'); still(f'{tmp}/fin.png', 3.4, f'{tmp}/c99.mp4', fade_in=True); clips.append(f'{tmp}/c99.mp4')
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{c}'\n" for c in clips))
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', f'{tmp}/v.mp4'])
    dur = 2.4 + D * len(spec['pasos']) + 3.4
    music(preset, dur, f'{tmp}/a.wav')
    run(['ffmpeg', '-y', '-i', f'{tmp}/v.mp4', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out])
    if os.path.getsize(out) > 3_800_000:
        small = out.replace('.mp4', '-ligero.mp4')
        run(['ffmpeg', '-y', '-i', out, '-c:v', 'libx264', '-crf', '32', '-c:a', 'copy', '-movflags', '+faststart', small])
        os.replace(small, out)
    print(out, os.path.getsize(out), 'bytes', f'{dur:.1f}s', style, preset)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
