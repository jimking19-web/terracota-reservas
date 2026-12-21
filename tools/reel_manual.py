#!/usr/bin/env python3
"""Genera un reel vertical de la serie «Manual para no hacer nada» de Terracota Suites.

Uso: python3 reel_manual.py capitulo.json salida.mp4
capitulo.json = {"numero": 1, "titulo": "La chimenea", "siguiente": "La bañera", "dibujo": "chimenea",
                 "pasos": [{"foto": 120, "texto": "Coge dos troncos.\nLos más secos.", "dibujo": "lena"}, ...]}
"dibujo" (opcional) = nombre de un PNG de tools/pegatinas (vasija, vino, chimenea, cascada, arcos,
noche, lena, banera, vela, siesta). Si un paso no lo lleva, usa el del capítulo.
Las fotos se descargan de la web de reservas (/foto/<id>). Un paso también puede llevar "imagen" (ruta a una foto,
relativa a la carpeta tools, p. ej. "fotos-archivo/salto-del-usero.jpg") y "credito" (autor y licencia, que se ve en
pequeño arriba de la foto; obligatorio con fotos de archivo, ver fotos-archivo/CREDITOS.md). "x" (0 a 1, opcional) elige
qué parte de una foto apaisada se ve: 0 izquierda, 0.5 centro, 1 derecha.
Música suave generada (sin derechos).
Necesita: Python 3 + Pillow, ffmpeg. El resultado pesa < 3,8 MB para poder subirlo a Instagram.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

WEB = 'https://terracota-reservas.podium-cloud.workers.dev'
W, H, D = 1080, 1920, 3.0
TERRA, PAPER, INK = (168, 74, 46), (244, 236, 222), (40, 32, 28)

def font(cands, size):
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

MONO = ['/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf', '/System/Library/Fonts/Courier.ttc']
MONOB = ['/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf', '/System/Library/Fonts/Courier.ttc']
SERIF = ['/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf', '/System/Library/Fonts/Supplemental/Georgia Italic.ttf']

PEG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pegatinas')

def peg(name, size):
    path = os.path.join(PEG, f'{name}.png')
    if not name or not os.path.exists(path):
        return None
    return Image.open(path).convert('RGBA').resize((size, size), Image.LANCZOS)

def disco(name, size):
    """Dibujito dentro de un círculo crema, para fondos de color."""
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, size - 1, size - 1), fill=PAPER + (255,))
    p = peg(name, int(size * 0.66))
    if p:
        im.alpha_composite(p, ((size - p.width) // 2, (size - p.height) // 2))
    return im

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

TOOLS = os.path.dirname(os.path.abspath(__file__))

def cover(path, fx=0.5):
    im = Image.open(path).convert('RGB'); w, h = im.size
    tw, th = int(W * 1.12), int(H * 1.12)
    s = max(tw / w, th / h); im = im.resize((int(w * s) + 1, int(h * s) + 1), Image.LANCZOS); w, h = im.size
    l, t = int((w - tw) * fx), (h - th) // 2
    return im.crop((l, t, l + tw, t + th))

def main(spec_path, out):
    spec = json.load(open(spec_path, encoding='utf-8'))
    tmp = tempfile.mkdtemp()
    mono, monob, serif = font(MONO, 46), font(MONOB, 36), font(SERIF, 70)
    clips = []
    # Portada del capítulo
    card = Image.new('RGB', (W, H), TERRA); d = ImageDraw.Draw(card)
    d.text((W // 2, 760), 'MANUAL PARA NO HACER NADA', font=monob, fill=PAPER, anchor='mm')
    d.text((W // 2, 900), f"Capítulo {spec['numero']}", font=serif, fill=PAPER, anchor='mm')
    d.text((W // 2, 1000), spec['titulo'], font=serif, fill=PAPER, anchor='mm')
    if spec.get('dibujo'):
        card.paste(disco(spec['dibujo'], 300), (W // 2 - 150, 330), disco(spec['dibujo'], 300))
    card.save(f'{tmp}/portada.png')
    run(['ffmpeg', '-y', '-loop', '1', '-t', '2.2', '-i', f'{tmp}/portada.png', '-vf', 'fade=out:st=1.9:d=0.3,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-crf', '28', f'{tmp}/c00.mp4'])
    clips.append(f'{tmp}/c00.mp4')
    for i, paso in enumerate(spec['pasos'], 1):
        if paso.get('imagen'):
            src = os.path.join(TOOLS, paso['imagen'])
        else:
            src = f"{tmp}/f{i}.jpg"
            run(['curl', '-sfL', '-A', 'Mozilla/5.0 (Terracota reel)', '-o', src, f"{WEB}/foto/{paso['foto']}"])
        cover(src, paso.get('x', 0.5)).save(f'{tmp}/bg{i}.png')
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if paso.get('credito'):
            cf = font(MONO, 24); txt = 'Foto: ' + paso['credito']
            l, t, r, b = d.textbbox((W // 2, 230), txt, font=cf, anchor='mm')
            d.rounded_rectangle((l - 18, t - 10, r + 18, b + 10), radius=16, fill=(0, 0, 0, 110))
            d.text((W // 2, 230), txt, font=cf, fill=(255, 255, 255, 230), anchor='mm')
        lines = paso['texto'].count('\n') + 1
        y0 = 1330; y1 = y0 + 150 + lines * 64
        d.rectangle((90, y0, 990, y1), fill=PAPER + (236,))
        d.text((140, y0 + 45), f"CAPÍTULO {spec['numero']} · PASO {i}", font=monob, fill=TERRA)
        d.multiline_text((140, y0 + 120), paso['texto'], font=mono, fill=INK, spacing=18)
        st = peg(paso.get('dibujo') or spec.get('dibujo'), 220)
        if st:
            st = st.rotate(-8 if i % 2 else 8, resample=Image.BICUBIC, expand=True)
            ov.alpha_composite(st, (990 - st.width + 30, y0 - st.height + 50))
        ov.save(f'{tmp}/ov{i}.png')
        zoom = "1+0.0009*on" if i % 2 else "1.12-0.0009*on"
        run(['ffmpeg', '-y', '-loop', '1', '-t', str(D), '-i', f'{tmp}/bg{i}.png', '-loop', '1', '-t', str(D), '-i', f'{tmp}/ov{i}.png',
             '-filter_complex', f"[0]zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,format=yuv420p[b];[1]format=rgba,fade=in:st=0.35:d=0.4:alpha=1[o];[b][o]overlay=0:0,fade=in:st=0:d=0.25,fade=out:st={D-0.25}:d=0.25",
             '-t', str(D), '-r', '30', '-c:v', 'libx264', '-crf', '28', '-pix_fmt', 'yuv420p', f'{tmp}/c{i:02d}.mp4'])
        clips.append(f'{tmp}/c{i:02d}.mp4')
    fin = Image.new('RGB', (W, H), TERRA); d = ImageDraw.Draw(fin)
    d.text((W // 2, 760), f"Fin del capítulo {spec['numero']}.", font=serif, fill=PAPER, anchor='mm')
    if spec.get('siguiente'):
        d.text((W // 2, 880), f"Próximo: {spec['siguiente']}", font=mono, fill=PAPER, anchor='mm')
    d.text((W // 2, 1000), 'Terracota Suites · Bullas', font=monob, fill=PAPER, anchor='mm')
    d.text((W // 2, 1070), 'reserva directa en la bio', font=monob, fill=PAPER, anchor='mm')
    se = peg('sello', 300)
    if se:
        fin.paste(se, (W // 2 - 150, 1220), se)
    fin.save(f'{tmp}/fin.png')
    run(['ffmpeg', '-y', '-loop', '1', '-t', '2.6', '-i', f'{tmp}/fin.png', '-vf', 'fade=in:st=0:d=0.4,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-crf', '28', f'{tmp}/c99.mp4'])
    clips.append(f'{tmp}/c99.mp4')
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{c}'\n" for c in clips))
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', f'{tmp}/v.mp4'])
    dur = 2.2 + D * len(spec['pasos']) + 2.6
    # Acordes suaves La m - Fa - Do - Sol que se repiten, con una campanita; varían de tono según el capítulo
    k = 2 ** ((spec['numero'] % 5 - 2) / 12)
    ch = [(220, 261.6, 329.6), (174.6, 220, 261.6), (130.8, 196, 329.6), (196, 246.9, 293.7)]
    parts = []
    for j, (a, b, c) in enumerate(ch):
        parts.append(f"0.06*(sin(2*PI*{a*k:.1f}*t)+sin(2*PI*{b*k:.1f}*t)+sin(2*PI*{c*k:.1f}*t))*eq(mod(floor(t/3.75),4),{j})")
    expr = '+'.join(parts) + f"+0.03*sin(2*PI*{880*k:.1f}*t)*exp(-6*mod(t,0.9375))"
    run(['ffmpeg', '-y', '-f', 'lavfi', '-i', f"aevalsrc='{expr}':s=44100", '-t', f'{dur:.2f}',
         '-af', f'lowpass=f=1800,aecho=0.8:0.7:180|360:0.35|0.2,afade=in:st=0:d=1,afade=out:st={dur-1.5:.2f}:d=1.5,volume=1.6', f'{tmp}/a.wav'])
    run(['ffmpeg', '-y', '-i', f'{tmp}/v.mp4', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out])
    size = os.path.getsize(out)
    if size > 3_800_000:
        small = out.replace('.mp4', '-ligero.mp4')
        run(['ffmpeg', '-y', '-i', out, '-c:v', 'libx264', '-crf', '32', '-c:a', 'copy', '-movflags', '+faststart', small])
        os.replace(small, out)
    print(out, os.path.getsize(out), 'bytes', f'{dur:.1f}s')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
