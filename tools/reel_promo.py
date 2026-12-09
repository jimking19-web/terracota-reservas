#!/usr/bin/env python3
"""Reel vertical de promoción de Terracota Suites (vales regalo, ofertas…), con el mismo estilo
que la serie «Manual para no hacer nada» pero con portada, etiqueta y cierre libres.

Uso: python3 reel_promo.py promo.json salida.mp4
promo.json = {
  "tono": 3,                                   # cambia ligeramente la música (entero)
  "portada": ["UN REGALO QUE NO SE ENVUELVE", "Regala una noche", "en Terracota"],
  "etiqueta": "IDEA REGALO",                   # texto pequeño encima de cada paso
  "pasos": [{"foto": 103, "texto": "Frase corta.\\nSegunda línea."}, ...],
  "cierre": ["Regala una noche", "1 noche 200 € · 2 noches 375 €", "llega al momento por email", "enlace en la bio"]
}
Primera línea de portada en versalitas; las dos siguientes en cursiva grande. En el cierre, la primera
línea va en cursiva grande y el resto en letra de máquina. Música suave generada (sin derechos).
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_manual import W, H, D, TERRA, PAPER, INK, WEB, MONO, MONOB, SERIF, font, run, cover
from PIL import Image, ImageDraw


def main(spec_path, out):
    spec = json.load(open(spec_path, encoding='utf-8'))
    tmp = tempfile.mkdtemp()
    mono, monob, serif = font(MONO, 46), font(MONOB, 36), font(SERIF, 70)
    clips = []
    card = Image.new('RGB', (W, H), TERRA); d = ImageDraw.Draw(card)
    p = spec['portada']
    d.text((W // 2, 760), p[0], font=monob, fill=PAPER, anchor='mm')
    for j, line in enumerate(p[1:]):
        d.text((W // 2, 900 + j * 100), line, font=serif, fill=PAPER, anchor='mm')
    card.save(f'{tmp}/portada.png')
    run(['ffmpeg', '-y', '-loop', '1', '-t', '2.4', '-i', f'{tmp}/portada.png', '-vf', 'fade=out:st=2.1:d=0.3,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-crf', '28', f'{tmp}/c00.mp4'])
    clips.append(f'{tmp}/c00.mp4')
    for i, paso in enumerate(spec['pasos'], 1):
        src = f'{tmp}/f{i}.jpg'
        run(['curl', '-sfL', '-A', 'Mozilla/5.0 (Terracota reel)', '-o', src, f"{WEB}/foto/{paso['foto']}"])
        cover(src).save(f'{tmp}/bg{i}.png')
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        lines = paso['texto'].count('\n') + 1
        y0 = 1330; y1 = y0 + 150 + lines * 64
        d.rectangle((90, y0, 990, y1), fill=PAPER + (236,))
        d.text((140, y0 + 45), spec.get('etiqueta', 'TERRACOTA SUITES'), font=monob, fill=TERRA)
        d.multiline_text((140, y0 + 120), paso['texto'], font=mono, fill=INK, spacing=18)
        ov.save(f'{tmp}/ov{i}.png')
        zoom = "1+0.0009*on" if i % 2 else "1.12-0.0009*on"
        run(['ffmpeg', '-y', '-loop', '1', '-t', str(D), '-i', f'{tmp}/bg{i}.png', '-loop', '1', '-t', str(D), '-i', f'{tmp}/ov{i}.png',
             '-filter_complex', f"[0]zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,format=yuv420p[b];[1]format=rgba,fade=in:st=0.35:d=0.4:alpha=1[o];[b][o]overlay=0:0,fade=in:st=0:d=0.25,fade=out:st={D-0.25}:d=0.25",
             '-t', str(D), '-r', '30', '-c:v', 'libx264', '-crf', '28', '-pix_fmt', 'yuv420p', f'{tmp}/c{i:02d}.mp4'])
        clips.append(f'{tmp}/c{i:02d}.mp4')
    fin = Image.new('RGB', (W, H), TERRA); d = ImageDraw.Draw(fin)
    c = spec['cierre']
    d.text((W // 2, 740), c[0], font=serif, fill=PAPER, anchor='mm')
    for j, line in enumerate(c[1:]):
        d.text((W // 2, 870 + j * 80), line, font=mono if j == 0 else monob, fill=PAPER, anchor='mm')
    fin.save(f'{tmp}/fin.png')
    run(['ffmpeg', '-y', '-loop', '1', '-t', '3.4', '-i', f'{tmp}/fin.png', '-vf', 'fade=in:st=0:d=0.4,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-crf', '28', f'{tmp}/c99.mp4'])
    clips.append(f'{tmp}/c99.mp4')
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in clips))
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', f'{tmp}/v.mp4'])
    dur = 2.4 + D * len(spec['pasos']) + 3.4
    k = 2 ** ((int(spec.get('tono', 0)) % 5 - 2) / 12)
    ch = [(220, 261.6, 329.6), (174.6, 220, 261.6), (130.8, 196, 329.6), (196, 246.9, 293.7)]
    parts = [f"0.06*(sin(2*PI*{a*k:.1f}*t)+sin(2*PI*{b*k:.1f}*t)+sin(2*PI*{cc*k:.1f}*t))*eq(mod(floor(t/3.75),4),{j})" for j, (a, b, cc) in enumerate(ch)]
    expr = '+'.join(parts) + f"+0.03*sin(2*PI*{880*k:.1f}*t)*exp(-6*mod(t,0.9375))"
    run(['ffmpeg', '-y', '-f', 'lavfi', '-i', f"aevalsrc='{expr}':s=44100", '-t', f'{dur:.2f}',
         '-af', f'lowpass=f=1800,aecho=0.8:0.7:180|360:0.35|0.2,afade=in:st=0:d=1,afade=out:st={dur-1.5:.2f}:d=1.5,volume=1.6', f'{tmp}/a.wav'])
    run(['ffmpeg', '-y', '-i', f'{tmp}/v.mp4', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out])
    if os.path.getsize(out) > 3_800_000:
        small = out.replace('.mp4', '-ligero.mp4')
        run(['ffmpeg', '-y', '-i', out, '-c:v', 'libx264', '-crf', '32', '-c:a', 'copy', '-movflags', '+faststart', small])
        os.replace(small, out)
    print(out, os.path.getsize(out), 'bytes', f'{dur:.1f}s')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
