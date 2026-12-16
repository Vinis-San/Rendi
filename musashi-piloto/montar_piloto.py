import json
import math
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FRAMES_DIR = ROOT / 'frames'
AUDIO_DIR = ROOT / 'audio'
CENAS_DIR = ROOT / 'cenas'
OUT_DIR = ROOT / 'entrega'
OUT_DIR.mkdir(parents=True, exist_ok=True)

FPS = 24
N_FRAMES = 384

# Legendas curtas (2-4 palavras) sincronizadas aos timestamps da voz
LEGENDAS = [
    (0,   28, "Como vencer"),
    (28,  60, "a maior espada do Japão"),
    (60,  104, "com um pedaço de remo?"),
    (114, 150, "Em 1612, Kojirô"),
    (150, 196, "esperava na praia"),
    (196, 256, "com 90 cm de aço."),
    (266, 304, "Musashi veio de barco,"),
    (304, 342, "lascando o remo"),
    (342, 384, "antes de saltar na maré."),
]


def load_font(size):
    for p in [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
    ]:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def montar_folhas():
    # 1. Folha de revisão: 14 frames (2 por plano) com título e número do quadro
    cortes = json.loads((CENAS_DIR / 'cortes.json').read_text(encoding='utf-8'))
    amostras = []
    for idx, c in enumerate(cortes):
        ini = c['inicio']
        fim = cortes[idx + 1]['inicio'] if idx + 1 < len(cortes) else N_FRAMES
        meio = (ini + fim) // 2
        amostras.append((ini + 2, f"{c['plano']} (q{ini+2})"))
        amostras.append((meio, f"{c['plano']} (q{meio})"))

    tw, th = 270, 480
    cols = 7
    rows = math.ceil(len(amostras) / cols)
    sheet = Image.new('RGB', (cols * tw, rows * th), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    font = load_font(16)
    for idx, (f, label) in enumerate(amostras):
        fp = FRAMES_DIR / f'f{f:04d}.png'
        if not fp.is_file():
            continue
        im = Image.open(fp).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        x = (idx % cols) * tw
        y = (idx // cols) * th
        sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + tw, y + 26], fill=(15, 16, 22))
        draw.text((x + 6, y + 5), label[:30], fill=(255, 232, 130), font=font)
    sheet.save(OUT_DIR / 'folha_revisao.png')

    # 2. Folha cega: 1 quadro a cada 12 quadros, 540 px de altura, SEM legenda
    cega_frames = list(range(0, N_FRAMES, 12))
    cw, ch = 304, 540
    ccols = 8
    crows = math.ceil(len(cega_frames) / ccols)
    cega = Image.new('RGB', (ccols * cw, crows * ch), (18, 20, 26))
    for idx, f in enumerate(cega_frames):
        fp = FRAMES_DIR / f'f{f:04d}.png'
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

    # Maré suave contínua ao fundo
    noise = rng.normal(0, 1, n)
    kernel = np.ones(45) / 45.0
    surf = np.convolve(noise, kernel, mode='same')
    env_mare = 0.045 * (0.65 + 0.35 * np.sin(2 * pi_val() * 0.28 * t))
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
        else:
            w = np.convolve(rng.normal(0, 1, ln), np.ones(12) / 12.0, mode='same')
        sig[i0:i0 + ln] += w * env * amp

    # Desembainhar metálico (q12)
    add_burst(12, 0.45, 2200, 0.14, 'metal')
    # Raspar madeira (q60, q74, q88)
    for q in (60, 74, 88):
        add_burst(q, 0.16, 480, 0.16, 'wood')
    # Splash bainha (q134) e salto (q318)
    add_burst(134, 0.45, 300, 0.22, 'splash')
    add_burst(318, 0.70, 240, 0.34, 'splash')

    pcm = np.clip(sig, -0.95, 0.95)
    pcm16 = (pcm * 32767).astype('<i2')
    with wave.open(str(wav_path), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def pi_val():
    return math.pi


def mixar_audio(sfx_wav: Path, mix_wav: Path):
    voz = AUDIO_DIR / 'piloto_voz.mp3'
    subprocess.run([
        'ffmpeg', '-y', '-v', 'error',
        '-i', str(voz), '-i', str(sfx_wav),
        '-filter_complex',
        '[0:a]volume=1.0[v];[1:a]volume=0.45[s];[v][s]amix=inputs=2:duration=longest:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]',
        '-map', '[a]', '-ar', '48000', '-ac', '2', str(mix_wav),
    ], check=True)


def render_legendados(leg_dir: Path):
    leg_dir.mkdir(parents=True, exist_ok=True)
    font = load_font(42)
    for f in range(N_FRAMES):
        src = FRAMES_DIR / f'f{f:04d}.png'
        dst = leg_dir / f'f{f:04d}.png'
        txt = next((t for a, b, t in LEGENDAS if a <= f < b), None)
        if not txt:
            dst.write_bytes(src.read_bytes())
            continue
        im = Image.open(src).convert('RGB')
        draw = ImageDraw.Draw(im)
        bbox = draw.textbbox((0, 0), txt, font=font)
        tw = bbox[2] - bbox[0]
        x = (720 - tw) // 2
        y = 1045
        draw.text((x, y), txt, font=font, fill=(255, 224, 72), stroke_width=4, stroke_fill=(16, 14, 22))
        im.save(dst)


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
    montar_folhas()
    sfx_wav = OUT_DIR / '_sfx.wav'
    mix_wav = OUT_DIR / '_mix.wav'
    gerar_sfx(sfx_wav)
    mixar_audio(sfx_wav, mix_wav)
    encode_mp4(FRAMES_DIR, mix_wav, OUT_DIR / 'musashi_piloto_limpo.mp4')
    leg_dir = ROOT / 'frames_leg'
    render_legendados(leg_dir)
    encode_mp4(leg_dir, mix_wav, OUT_DIR / 'musashi_piloto_15s.mp4')
    sfx_wav.unlink(missing_ok=True)
    mix_wav.unlink(missing_ok=True)
    print('ENTREGA PRONTA EM:', OUT_DIR, flush=True)


if __name__ == '__main__':
    main()
