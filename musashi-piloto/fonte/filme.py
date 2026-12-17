from pathlib import Path
import sys
import json
import random
from math import pi, sin, cos, radians, sqrt
import numpy as np
import bpy as b
from mathutils import Vector, Euler, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio import setup
import mundo as m
from mundo import key, box, obj, line, pigment
import rio

P = Path(__file__).resolve().parent
D = P.parent
OBJ_DIR = D / 'objetos'

sc = setup()
sc.name = 'Musashi • Piloto 15s'
sc.frame_start = 0
sc.frame_end = 383
sc.cycles.max_bounces = 1
sc.render.resolution_x = 720
sc.render.resolution_y = 1280
sc.render.image_settings.compression = 8
sc.render.image_settings.color_mode = 'RGB'

cam = sc.camera
cd = cam.data
cam.rotation_mode = 'QUATERNION'
cd.type = 'PERSP'
cd.sensor_fit = 'VERTICAL'
cd.sensor_height = 36
cd.clip_start = 0.018
cd.dof.use_dof = True
cd.dof.aperture_fstop = 7.0

rio.sky(sc)
R = random.Random(1612)
u = R.uniform

# --- Helpers de cenário e props ---
def egg(name, p, r, h, parent=None, n=14):
    V, F = [], []
    angs = np.linspace(-1.569, 1.569, 12)
    for j, a in enumerate(angs):
        z = p[2] + r[2] * sin(a)
        rx = r[0] * cos(a)
        ry = r[1] * cos(a)
        for i in range(n):
            t = 2 * pi * i / n
            V.append((p[0] + rx * sin(t), p[1] - ry * cos(t), z))
            if j:
                l = (j - 1) * n + i
                rr = (j - 1) * n + (i + 1) % n
                F.append((l, rr, rr + n, l + n))
    F.extend([tuple(range(n))[::-1], tuple(range(len(V) - n, len(V)))])
    return m.mesh(name, V, F, h, parent)

def importar_sculta(nome_glb, colecao, cores_map):
    pai = b.data.objects.new(nome_glb, None)
    colecao.objects.link(pai)
    antes = set(b.data.objects)
    b.ops.import_scene.gltf(filepath=str(OBJ_DIR / f'{nome_glb}.glb'))
    novos = [o for o in b.data.objects if o not in antes]
    for o in novos:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        colecao.objects.link(o)
        if o.type != 'MESH':
            continue
        mw = o.matrix_world.copy()
        o.parent = pai
        o.matrix_world = mw
        if o.data and o.data.materials:
            for idx, mat in enumerate(o.data.materials):
                if not mat:
                    continue
                mname = mat.name.split('.')[0].lower()
                cor_spec = None
                for k, v in cores_map.items():
                    if k in mname:
                        cor_spec = v
                        break
                if cor_spec:
                    o.data.materials[idx] = pigment(cor_spec)
    for o in novos:
        if o.type == 'EMPTY':
            for f in list(o.children):
                mw = f.matrix_world.copy()
                f.parent = pai
                f.matrix_world = mw
            b.data.objects.remove(o, do_unlink=True)
    return pai

def load_ator(name):
    with b.data.libraries.load(str(D / 'elenco' / f'{name}.blend'), link=False) as (src, tgt):
        tgt.collections = [f'FAROL_{name}']
    col = tgt.collections[0]
    sc.collection.children.link(col)
    rig = next(o for o in col.objects if o.type == 'ARMATURE')
    rig.rotation_mode = 'XYZ'
    return rig, col

def move(o, f, pos, x=0, y=0, z=0):
    key(o, 'location', f, pos)
    key(o, 'rotation_euler', f, tuple(radians(a) for a in (x, y, z)))

# --- Cenário: Praia de Funashima e Estreito de Kanmon (1612) ---
m.group('Funashima')
ilha = obj('Ilha de Funashima')
m.water(ilha, 36)

# Banco de areia inclinada entrando no mar
box('Areia seca', (4.5, 0.0, 0.10), (14.0, 26.0, 0.28), 'deb886/9c7458', ilha, 0.06)
praia = box('Areia molhada', (-1.5, 0.0, -0.02), (6.5, 26.0, 0.14), 'c4986a/7f5a44', ilha, 0.03)
praia.rotation_euler.y = radians(2.4)

# Espuma na linha da maré
for j in range(28):
    y = -11.0 + j * 0.85
    esp = line('Espuma maré', [(-2.65 + 0.12 * sin(k + j), y + k * 0.18, 0.042) for k in range(6)],
               0.024, '#eaf3ec', ilha, [0.15, 0.8, 1.0, 0.9, 0.6, 0.1])
    for f in (0, 192, 383):
        key(esp, 'location', f, (0.08 * sin(f * 0.06 + j), 0, 0.008 * cos(f * 0.08 + j)))

# Rochas costeiras e ilhas distantes no horizonte
for x, y, r in [(5.2, 6.5, 1.4), (6.5, -5.8, 1.8), (4.8, 10.2, 1.1), (-0.8, 14.5, 2.2), (3.4, -11.2, 1.5)]:
    egg('Rocha', (x, y, 0.18), (r, r * 0.78, r * 0.48), '6c6a74/3f3d4a', ilha, 12)

for x, y, w, h in [(-24.0, 24.0, 18.0, 3.2), (4.0, 28.0, 26.0, 4.8), (24.0, 22.0, 14.0, 2.6)]:
    egg('Ilha distante', (x, y, -0.2), (w * 0.5, 4.5, h), '#7da3b8', ilha, 14)

# --- Elenco ---
K, col_K = load_ator('KOJIRO')
M, col_M = load_ator('MUSASHI')
poses = json.loads((D / 'elenco' / 'poses.json').read_text(encoding='utf-8'))

def pose(r, f, nome, pos, ang_z, head=(0, 0, 0), lean=(0, 0, 0)):
    key(r, 'location', f, pos)
    key(r, 'rotation_euler', f, (radians(lean[0]), radians(lean[1]), radians(ang_z)))
    for pb in r.pose.bones:
        pb.rotation_quaternion = poses['poses'][nome].get(pb.name, (1, 0, 0, 0))
        if pb.name == 'head':
            pb.rotation_quaternion = Euler(tuple(map(radians, head))).to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)
        if pb.name == 'hips':
            pb.location = [x * r.get('altura', 1.8) / 1.8 for x in poses['deslocamentos'].get(nome, {}).get(pb.name, [0, 0, 0])]
            pb.keyframe_insert('location', frame=f)

# --- Objetos Sculta importados no estilo Cel-3D ---
m.group('Objetos Cena')
barco = importar_sculta('barco', m.co, {'madeira_casco': '6d4429/3c231c', 'madeira_banco': '8c5a37/523222'})
nodachi = importar_sculta('nodachi', m.co, {'aco': 'd6e2ec/6f849a', 'ouro': 'e3b34c/9a6823', 'guarda': '272b38/151620', 'punho': '282330/15121d'})
bainha = importar_sculta('bainha', m.co, {'laca': '1d1a26/0e0d15', 'ouro': 'e3b34c/9a6823'})
remo = importar_sculta('remo_entalhado', m.co, {'madeira_remo': '9e6f40/5c3b25', 'madeira_entalhe': 'c99a62/7d5535'})
faca = importar_sculta('faca_curta', m.co, {'aco': 'dce6f0/768ba1', 'guarda': '2a2e3b', 'punho': '282330/15121d'})

# Lascas de madeira voando em P02 (f54..f108)
lascas = []
for j in range(5):
    la = box(f'Lasca_{j}', (0, 0, -10), (0.045, 0.014, 0.008), 'd8aa6e/8a5e36', None)
    lascas.append(la)
    for k in range(3):
        t0 = 60 + k * 14 + j * 2
        if t0 < 106:
            key(la, 'location', t0 - 1, (-7.1, -0.1, -10))
            key(la, 'location', t0, (-7.12 + 0.05 * j, -0.15, 0.85))
            key(la, 'location', t0 + 8, (-6.85 + 0.14 * j, -0.35 - 0.08 * j, 0.55))
            key(la, 'location', t0 + 12, (-6.8, -0.4, -10))

# Ondas e gotas da bainha (P03, f128..f172) e do salto (P06, f314..f342)
def splash_rings(cx, cy, f_hit, n_rings=3):
    for n in range(n_rings):
        ring = line('Onda água', [(0.24 * cos(t), 0.18 * sin(t), 0) for t in np.linspace(0, 2 * pi, 20)],
                    0.015, '#f4efe0', None, cy=True)
        ring.location = (cx, cy, 0.045)
        for fr, sc_xy in [(f_hit - 1, 0.01), (f_hit + n * 4, 0.35), (f_hit + 12 + n * 5, 1.45), (f_hit + 24 + n * 5, 2.2)]:
            if fr <= 383:
                key(ring, 'scale', fr, (sc_xy, sc_xy, 1.0))

splash_rings(-0.22, 0.15, 134, 3)
splash_rings(-3.30, 0.00, 318, 3)

for j in range(10):
    gota = egg(f'Gota_{j}', (0, 0, -10), (0.022, 0.022, 0.036), '#fff6de', None, 8)
    for fr, dx, dz in [(317, 0, -10), (318, 0.05 * cos(j), 0.06), (324, 0.28 * cos(j * 1.7), 0.42), (332, 0.45 * cos(j * 1.7), 0.02), (334, 0, -10)]:
        key(gota, 'location', fr, (-3.30 + dx, 0.28 * sin(j * 1.7), dz))

# --- Trajetória do Barco (P02 até P07) ---
def barco_pos(f):
    if f < 258:
        t = max(0.0, (f - 54) / 204.0)
        return (-8.5 + 3.7 * t, -0.15, 0.02 + 0.018 * sin(f * 0.22))
    # Desacelera encostando na areia rasa
    t = min(1.0, (f - 258) / 42.0)
    ease = 1.0 - (1.0 - t) ** 2
    return (-4.8 + 0.55 * ease, -0.15, 0.02 + 0.01 * sin(f * 0.18))

for f in [0, 54, 108, 174, 258, 300, 342, 383]:
    bx, by, bz = barco_pos(f)
    move(barco, f, (bx, by, bz), z=90, x=1.5 * sin(f * 0.15))

# --- Animação dos Personagens & Props ---
# Kojirō na praia rasa (x ~ 0.05, y ~ 0.10, z ~ 0.02)
for f in [0, 24, 53, 108, 134, 173, 174, 216, 257, 342, 383]:
    p_nome = 'Segurar' if f < 174 else 'Base'
    if f in (216, 257, 342, 383):
        p_nome = 'Segurar'
    pose(K, f, p_nome, (0.08, 0.12, 0.03), 90, head=(0, -4 if f >= 174 else 2, -6 if f >= 174 else 0))

# Musashi no barco (P02, P05) e saltando para a maré rasa (P06, P07)
for f in [0, 53]:
    pose(M, f, 'Sentar', (-8.4, -0.15, 0.14), -90)
for f in [54, 80, 107]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Sentar', (bx + 0.35, by, bz + 0.12), -90, head=(0, 8, -4))
for f in [258, 280, 299]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Em pé após esforço', (bx + 1.15, by, bz + 0.20), -90, head=(0, 2, 0))
for f, pos_m, p_m, lean_m in [
    (300, (-3.65, -0.05, 0.24), 'Passada de perfil', (0, 8, 0)),
    (318, (-3.30, 0.00, 0.02), 'Agachar', (0, 10, 0)),
    (335, (-3.25, 0.00, 0.03), 'Em pé após esforço', (0, 2, 0)),
    (342, (-3.22, 0.00, 0.03), 'Segurar', (0, -2, 0)),
    (383, (-3.18, 0.00, 0.03), 'Segurar', (0, -3, 0)),
]:
    pose(M, f, p_m, pos_m, -90, head=(0, -3, 0), lean=lean_m)

# Posição da Nodachi (P01 desembainhando, P04 e P07 em guarda)
for f, pos_n, rot_n in [
    (0,   (-0.18, -0.15, 0.92), (72, 18, -10)),
    (26,  (-0.08, -0.22, 1.05), (58, 10, -25)),
    (53,  (-0.04, -0.26, 1.16), (42, -5, -45)),
    (108, (-0.04, -0.24, 1.14), (36, -8, -50)),
    (174, (-0.06, -0.22, 1.10), (34, -10, -55)),
    (257, (-0.04, -0.24, 1.14), (30, -8, -52)),
    (342, (-0.05, -0.24, 1.12), (32, -8, -54)),
    (383, (-0.05, -0.24, 1.12), (32, -8, -54)),
]:
    move(nodachi, f, pos_n, *rot_n)

# Posição da Bainha (P01 na mão esquerda, P03 caindo e flutuando na maré)
for f, pos_b, rot_b in [
    (0,   (-0.20, -0.16, 0.90), (72, 18, -10)),
    (53,  (-0.22, 0.08, 0.88), (68, 12, 10)),
    (108, (-0.22, 0.12, 0.86), (72, 8, 15)),
    (124, (-0.22, 0.15, 0.62), (82, 4, 25)),
    (134, (-0.22, 0.15, 0.05), (90, 2, 32)),
    (173, (-0.25, 0.22, 0.04), (90, 0, 38)),
    (174, (-0.25, 0.22, -5.0), (90, 0, 38)),
    (383, (-0.25, 0.22, -5.0), (90, 0, 38)),
]:
    move(bainha, f, pos_b, *rot_b)

# Remo entalhado (P02 sendo lascado, P05-P07 na mão/ombro de Musashi)
for f in [54, 80, 107]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx + 0.68, by - 0.22, bz + 0.68), 64, 12, 18)
for f in [258, 299]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx + 1.32, by - 0.24, bz + 0.88), 32, 8, 0)
for f, pos_r, rot_r in [
    (300, (-3.45, -0.25, 0.92), (24, 12, 0)),
    (318, (-3.12, -0.24, 0.72), (18, 16, 0)),
    (342, (-3.05, -0.26, 1.05), (48, 22, -12)),
    (383, (-3.02, -0.26, 1.08), (52, 24, -14)),
]:
    move(remo, f, pos_r, *rot_r)

# Faca curta (P02 raspando a pá do remo, depois recolhida)
for f, dx, dz, rx in [(54, 0.88, 0.88, -35), (68, 0.96, 0.84, -45), (82, 0.88, 0.90, -30), (96, 0.98, 0.84, -48), (107, 0.86, 0.86, -32)]:
    bx, by, bz = barco_pos(f)
    move(faca, f, (bx + dx, by - 0.16, bz + dz), rx, 10, 75)
for f in [0, 53, 108, 383]:
    move(faca, f, (-10, -10, -10))

# --- IK de punhos nos props + medição de folgas ---
def ik(rig, f, side, target, pole):
    sc.frame_set(f)
    b.context.view_layer.update()
    U, F, H = [rig.pose.bones[tag + '.' + side] for tag in ['upper_arm', 'forearm', 'hand']]
    org = U.head.copy()
    dest = rig.matrix_world.inverted() @ Vector(target)
    a = U.length
    ab = F.length
    d = dest - org
    dist = min(d.length, a + ab - 0.001)
    d.normalize()
    n = Vector(pole)
    n = (n - d * n.dot(d)).normalized()
    u_len = (a * a - ab * ab + dist * dist) / (2 * dist)
    joint = org + d * u_len + n * sqrt(max(0.0, a * a - u_len * u_len))
    for el, to in [(U, joint), (F, dest)]:
        rm = (el.tail - el.head).rotation_difference(to - el.head) @ el.matrix.to_quaternion()
        el.matrix = Matrix.LocRotScale(el.head, rm, Vector((1, 1, 1)))
        b.context.view_layer.update()
    for el in [U, F, H]:
        el.location = (0, 0, 0)
        el.scale = (1, 1, 1)
        el.keyframe_insert('rotation_quaternion', frame=f, group=el.name)
    return round((rig.matrix_world @ H.head - Vector(target)).length * 1000.0, 2)

folgas = []
for f in [0, 26, 53, 174, 216, 257, 342, 383]:
    sc.frame_set(f)
    b.context.view_layer.update()
    p_mao_d = nodachi.matrix_world @ Vector((0, 0, 0.18))
    p_mao_e = nodachi.matrix_world @ Vector((0, 0, 0.06)) if f >= 174 else bainha.matrix_world @ Vector((0, 0, 0.72))
    fd = ik(K, f, 'R', p_mao_d, (0.4, -0.6, -0.6))
    fe = ik(K, f, 'L', p_mao_e, (-0.4, -0.6, -0.6))
    folgas.append(dict(frame=f, ator='KOJIRO', mao_D_mm=fd, mao_E_mm=fe))

for f in [54, 68, 82, 96, 107, 258, 299, 300, 318, 342, 383]:
    sc.frame_set(f)
    b.context.view_layer.update()
    if f <= 107:
        p_mao_e = remo.matrix_world @ Vector((0, 0, 0.45))
        p_mao_d = faca.matrix_world @ Vector((0, 0, 0.06))
    else:
        p_mao_d = remo.matrix_world @ Vector((0, 0, 0.35))
        p_mao_e = remo.matrix_world @ Vector((0, 0, 0.12))
    fd = ik(M, f, 'R', p_mao_d, (0.5, -0.5, -0.6))
    fe = ik(M, f, 'L', p_mao_e, (-0.5, -0.5, -0.6))
    folgas.append(dict(frame=f, ator='MUSASHI', mao_D_mm=fd, mao_E_mm=fe))

# --- Câmera nos 7 planos ---
def shot(a, z, name, p, q, t, v, lens=40):
    sc.timeline_markers.new(name, frame=a)
    for f in range(a, z):
        x = (f - a) / max(1, (z - 1 - a))
        e = x * x * (3 - 2 * x)
        u_t = 0.55 * x + 0.45 * e
        pt = Vector(p).lerp(Vector(q), u_t)
        target = Vector(t).lerp(Vector(v), u_t)
        look = target - pt
        rot = look.to_track_quat('-Z', 'Y')
        if rot.dot(cam.rotation_quaternion) < 0:
            rot.negate()
        key(cam, 'location', f, pt)
        key(cam, 'rotation_quaternion', f, rot)
        key(cd, 'lens', f, lens)
        key(cd.dof, 'focus_distance', f, look.length)

import planos
planos.montar(shot)

# --- Saídas e salvamento ---
cenas_dir = D / 'cenas'
cenas_dir.mkdir(exist_ok=True)
markers = sorted(sc.timeline_markers, key=lambda k: k.frame)
(cenas_dir / 'cortes.json').write_text(
    json.dumps([dict(inicio=o.frame, plano=o.name) for o in markers], ensure_ascii=False, indent=1),
    encoding='utf-8',
)
(cenas_dir / 'folgas.json').write_text(
    json.dumps(folgas, ensure_ascii=False, indent=1),
    encoding='utf-8',
)

import arte
arte.volume()

sc.frame_set(0)
sc.render.use_sequencer = False
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(
    filepath=str(cenas_dir / 'Musashi-Piloto.blend'),
    compress=True,
    relative_remap=True,
)
print('CENA SALVA:', cenas_dir / 'Musashi-Piloto.blend', 'folgas:', len(folgas), flush=True)
