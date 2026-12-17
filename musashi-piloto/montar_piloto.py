import json
import math
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
FRAMES_DIR = ROOT / 'frames'
AUDIO_DIR = ROOT / 'audio'
CENAS_DIR = ROOT / 'cenas'
OUT_DIR = ROOT / 'entrega'
OUT_DIR.mkdir(parents=True, exist_ok=True)

FPS = 24
N_FRAMES = 384

# Legendas curtas em CAIXA ALTA (regra M8: 2-4 palavras por vez)
LEGENDAS = [
    (0,   28, "COMO VENCER"),
    (28,  60, "A MAIOR ESPADA\nDO JAPÃO"),
    (60,  104, "COM UM PEDAÇO\nDE REMO?"),
    (114, 150, "EM 1612,\nKOJIRÔ"),
    (150, 196, "ESPERAVA NA PRAIA"),
    (196, 256, "COM 90 CM DE AÇO."),
    (266, 304, "MUSASHI VEIO\nDE BARCO,"),
    (304, 342, "LASCANDO O REMO"),
    (342, 384, "ANTES DE SALTAR\nNA MARÉ."),
]

# Borrão de chicote vertical nas trocas de lugar (regra M14)
CHICOTE = {}
for corte in (72, 108, 192, 258, 326, 354):
    CHICOTE[corte - 2] = 16
    CHICOTE[corte - 1] = 40
    CHICOTE[corte] = 40
    CHICOTE[corte + 1] = 16


def load_font(size):
    for p in [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
    ]:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def aplicar_acabamento(im: Image.Image, q: int) -> Image.Image:
    """Ordem exata de montagem-e-som.md: chicote -> brilho (bloom) -> tom quente -> grão."""
    arr = np.asarray(im, dtype=np.float32)

    # 1. Borrão vertical de chicote nas transições
    px = CHICOTE.get(q, 0)
    if px > 1:
        k = px
        pad = k // 2
        padded = np.pad(arr, ((pad, pad), (0, 0), (0, 0)), mode='edge')
        csum = np.cumsum(padded, axis=0)
        csum = np.vstack([np.zeros((1, arr.shape[1], 3), dtype=np.float32), csum])
        arr = (csum[k:k + arr.shape[0]] - csum[:arr.shape[0]]) / float(k)

    # 2. Bloom suave nas altas luzes (limiar 0.78, força 0.30, modo tela)
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    hi = np.clip((lum - 0.78) / 0.22, 0.0, 1.0)[:, :, None] * arr
    hi_im = Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=18))
    hi_arr = np.asarray(hi_im, dtype=np.float32)
    arr = 255.0 - (255.0 - arr) * (255.0 - hi_arr * 0.32) / 255.0

    # 3. Grade leve cel-anime (calor pêssego nas luzes, azul contido nas sombras)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.035 + 3.0, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.005, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.965, 0, 255)

    # 4. Grão de película (sigma=2.8, semente determinística por quadro)
    rng = np.random.default_rng(16120 + q)
    noise = rng.normal(0.0, 2.8, (arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    arr = np.clip(arr + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def desenhar_legenda_m8(im: Image.Image, txt: str, q: int, inicio: int) -> Image.Image:
    """Regra M8: CAIXA ALTA, amarela (214,190,20), contorno escuro 4px, sombra dura (+4,+4) e pop 92%->100%."""
    age = q - inicio
    scale = 0.92 if age == 0 else (0.96 if age == 1 else 1.0)
    fsize = max(24, int(round(44 * scale)))
    font = load_font(fsize)
    draw = ImageDraw.Draw(im)
    lines = txt.split('\n')
    line_h = int(fsize * 1.16)
    total_h = line_h * len(lines)
    y0 = int(1280 * 0.80 - total_h / 2)

    for idx, ln in enumerate(lines):
        bbox = draw.textbbox((0, 0), ln, font=font)
        tw = bbox[2] - bbox[0]
        x = (720 - tw) // 2
        y = y0 + idx * line_h
        # Sombra dura sem desfoque (+4, +4)
        draw.text((x + 4, y + 4), ln, font=font, fill=(18, 14, 8), stroke_width=4, stroke_fill=(18, 14, 8))
        # Texto amarelo editorial com contorno escuro
        draw.text((x, y), ln, font=font, fill=(234, 206, 36), stroke_width=4, stroke_fill=(26, 20, 10))
    return im


def montar_folhas(grade_dir: Path):
    cortes = json.loads((CENAS_DIR / 'cortes.json').read_text(encoding='utf-8'))
    amostras = []
    for idx, c in enumerate(cortes):
        ini = c['inicio']
        fim = cortes[idx + 1]['inicio'] if idx + 1 < len(cortes) else N_FRAMES
        meio = (ini + fim) // 2
        amostras.append((ini + 4, f"{c['plano']} (q{ini+4})"))
        amostras.append((meio, f"{c['plano']} (q{meio})"))

    tw, th = 270, 480
    cols = 7
    rows = math.ceil(len(amostras) / cols)
    sheet = Image.new('RGB', (cols * tw, rows * th), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    font = load_font(15)
    for idx, (f, label) in enumerate(amostras):
        fp = grade_dir / f'f{f:04d}.png'
        if not fp.is_file():
            continue
        im = Image.open(fp).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        x = (idx % cols) * tw
        y = (idx // cols) * th
        sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + tw, y + 26], fill=(15, 16, 22))
        draw.text((x + 6, y + 5), label[:30], fill=(255, 232, 130), font=font)
    sheet.save(OUT_DIR / 'folha_revisao.png')

    cega_frames = list(range(0, N_FRAMES, 12))
    cw, ch = 304, 540
    ccols = 8
    crows = math.ceil(len(cega_frames) / ccols)
    cega = Image.new('RGB', (ccols * cw, crows * ch), (18, 20, 26))
    for idx, f in enumerate(cega_frames):
        fp = grade_dir / f'f{f:04d}.png'
        if not fp.is_file():
            continue
        im = Image.open(fp).convert('RGB').resize((cw, ch), Image.Resampling.LANCZOS)
        cega.paste(im, ((idx % ccols) * cw, (idx // ccols) * ch))
    cega.save(OUT_DIR / 'folha_cega.png')


def gerar_sfx(wav_path: Path):
    sr = 48000
    dur = N_FRAMES / FPS
    n = int(sr * dur)
    t = np.arange(n) / sr
    rng = np.random.default_rng(1612)

    noise = rng.normal(0, 1, n)
    surf = np.convolve(noise, np.ones(45) / 45.0, mode='same')
    env_mare = 0.045 * (0.65 + 0.35 * np.sin(2 * math.pi * 0.28 * t))
    sig = surf * env_mare

    def add_burst(frame_idx, dur_s, freq_hz, amp, kind='noise'):
        i0 = int((frame_idx / FPS) * sr)
        ln = int(dur_s * sr)
        if i0 + ln >= n:
            return
        tt = np.arange(ln) / sr
        env = np.exp(-tt * (6.0 / dur_s)) * np.sin(np.pi * tt / dur_s) ** 0.4
        if kind == 'metal':
            w = (np.sin(2 * np.pi * freq_hz * tt) + 0.5 * np.sin(2 * np.pi * freq_hz * 1.47 * tt)) * 0.5
        elif kind == 'wood':
            w = np.sin(2 * np.pi * freq_hz * tt * np.exp(-tt * 4)) + 0.4 * rng.normal(0, 1, ln)
        elif kind == 'whoosh':
            w = np.convolve(rng.normal(0, 1, ln), np.ones(18) / 18.0, mode='same')
        else:
            w = np.convolve(rng.normal(0, 1, ln), np.ones(12) / 12.0, mode='same')
        sig[i0:i0 + ln] += w * env * amp

    add_burst(12, 0.45, 2200, 0.14, 'metal')
    for q in (60, 74, 88):
        add_burst(q, 0.16, 480, 0.16, 'wood')
    add_burst(132, 0.45, 300, 0.22, 'splash')
    add_burst(318, 0.70, 240, 0.34, 'splash')
    for corte in (54, 108, 258, 342):
        add_burst(corte - 2, 0.28, 320, 0.10, 'whoosh')

    pcm16 = (np.clip(sig, -0.95, 0.95) * 32767).astype('<i2')
    with wave.open(str(wav_path), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def mixar_audio(sfx_wav: Path, mix_wav: Path):
    voz = AUDIO_DIR / 'piloto_voz.mp3'
    subprocess.run([
        'ffmpeg', '-y', '-v', 'error',
        '-i', str(voz), '-i', str(sfx_wav),
        '-filter_complex',
        '[0:a]volume=1.0[v];[1:a]volume=0.45[s];[v][s]amix=inputs=2:duration=longest:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]',
        '-map', '[a]', '-ar', '48000', '-ac', '2', str(mix_wav),
    ], check=True)


def encode_mp4(img_dir: Path, audio_wav: Path, out_mp4: Path):
    subprocess.run([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', str(FPS),
        '-start_number', '0',
        '-i', str(img_dir / 'f%04d.png'),
        '-i', str(audio_wav),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17',
        '-c:a', 'aac', '-b:a', '192k',
        '-shortest', '-movflags', '+faststart',
        str(out_mp4),
    ], check=True)


def main():
    grade_dir = ROOT / 'frames_grade'
    leg_dir = ROOT / 'frames_leg'
    grade_dir.mkdir(parents=True, exist_ok=True)
    leg_dir.mkdir(parents=True, exist_ok=True)

    for f in range(N_FRAMES):
        src = FRAMES_DIR / f'f{f:04d}.png'
        im = Image.open(src).convert('RGB')
        im_g = aplicar_acabamento(im, f)
        im_g.save(grade_dir / f'f{f:04d}.png')

        match = next(((a, t) for a, b, t in LEGENDAS if a <= f < b), None)
        if match:
            im_l = desenhar_legenda_m8(im_g.copy(), match[1], f, match[0])
            im_l.save(leg_dir / f'f{f:04d}.png')
        else:
            im_g.save(leg_dir / f'f{f:04d}.png')

    montar_folhas(grade_dir)
    sfx_wav = OUT_DIR / '_sfx.wav'
    mix_wav = OUT_DIR / '_mix.wav'
    gerar_sfx(sfx_wav)
    mixar_audio(sfx_wav, mix_wav)
    encode_mp4(grade_dir, mix_wav, OUT_DIR / 'musashi_piloto_limpo.mp4')
    encode_mp4(leg_dir, mix_wav, OUT_DIR / 'musashi_piloto_15s.mp4')
    sfx_wav.unlink(missing_ok=True)
    mix_wav.unlink(missing_ok=True)
    print('ENTREGA v4 PRONTA EM:', OUT_DIR, flush=True)


if __name__ == '__main__':
    main()
