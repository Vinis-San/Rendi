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
import maos
import rio

P = Path(__file__).resolve().parent
D = P.parent
OBJ_DIR = D / 'objetos'

sc = setup()
sc.name = 'Musashi • Piloto v3'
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
cd.dof.aperture_fstop = 8.0

rio.sky(sc)
R = random.Random(1612)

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
    ctrl = next((o for o in col.objects if 'Expressão' in o.name), None)
    return rig, col, ctrl

def move(o, f, pos, x=0, y=0, z=0):
    key(o, 'location', f, pos)
    key(o, 'rotation_euler', f, tuple(radians(a) for a in (x, y, z)))

def fechar_mao(rig, f, side, tipo='pegar'):
    for bname, quat in maos.pose(side, tipo).items():
        if bname in rig.pose.bones:
            pb = rig.pose.bones[bname]
            pb.rotation_quaternion = quat
            pb.keyframe_insert('rotation_quaternion', frame=f)

# --- Cenário: Praia curva natural de Funashima (sem bordas retas!) ---
m.group('Funashima')
ilha = obj('Ilha de Funashima')
m.water(ilha, 36)

# Malha contínua de praia mergulhando suavemente sob a água em x ~ -0.15
nx, ny = 36, 44
xs = np.linspace(-3.5, 11.0, nx)
ys = np.linspace(-15.0, 15.0, ny)
V_praia = []
for y in ys:
    shore_x = -0.15 + 0.28 * sin(y * 0.42) + 0.14 * cos(y * 0.85)
    for x in xs:
        dx = x - shore_x
        if dx < 0:
            z = 0.02 + 0.11 * dx
        else:
            z = 0.02 + 0.045 * dx + 0.015 * sin(x * 0.7 + y * 0.3)
        V_praia.append((float(x), float(y), float(z)))
F_praia = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)
           for j in range(ny - 1) for i in range(nx - 1)]
praia_mesh = m.mesh('Praia curva', V_praia, F_praia, 'e8b88a/6b6a82', ilha)
praia_mesh.data.polygons.foreach_set('use_smooth', np.ones(len(F_praia), bool))

# Espuma suave seguindo a curva natural da linha d'água
for j in range(26):
    y0 = -11.0 + j * 0.88
    pts = []
    for k in range(6):
        yk = y0 + k * 0.18
        xk = -0.15 + 0.28 * sin(yk * 0.42) + 0.14 * cos(yk * 0.85)
        pts.append((xk, yk, 0.038))
    esp = line('Espuma maré', pts, 0.022, '#eaf3ec', ilha, [0.15, 0.8, 1.0, 0.9, 0.6, 0.1])
    for f in (0, 192, 383):
        key(esp, 'location', f, (0.06 * sin(f * 0.06 + j), 0, 0.006 * cos(f * 0.08 + j)))

# Rochas costeiras e ilhas distantes no horizonte
for x, y, r in [(4.8, 6.5, 1.4), (6.0, -5.8, 1.8), (4.4, 10.2, 1.1), (0.6, 14.5, 2.2), (3.4, -11.2, 1.5)]:
    egg('Rocha', (x, y, 0.22), (r, r * 0.78, r * 0.48), '6c6a74/3f3d4a', ilha, 12)

for x, y, w, h in [(-24.0, 24.0, 18.0, 3.2), (4.0, 28.0, 26.0, 4.8), (24.0, 22.0, 14.0, 2.6)]:
    egg('Ilha distante', (x, y, -0.2), (w * 0.5, 4.5, h), '#7da3b8', ilha, 14)

# --- Elenco ---
K, col_K, ctrl_K = load_ator('KOJIRO')
M, col_M, ctrl_M = load_ator('MUSASHI')
poses = json.loads((D / 'elenco' / 'poses.json').read_text(encoding='utf-8'))

if ctrl_K:
    ctrl_K['Tensão'] = 0.65
    ctrl_K.keyframe_insert('["Tensão"]', frame=0)
    ctrl_K['Tensão'] = 0.85
    ctrl_K.keyframe_insert('["Tensão"]', frame=174)
if ctrl_M:
    ctrl_M['Tensão'] = 0.55
    ctrl_M.keyframe_insert('["Tensão"]', frame=54)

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

# --- Trajetória do Barco (para em bx=-4.60 -> proa termina em x=-2.45, 80 cm livre de Musashi em x=-1.65!) ---
def barco_pos(f):
    if f < 54:
        return (-6.80, -0.05, 0.02)
    if f <= 108:
        t = (f - 54) / 54.0
        return (-6.80 + 0.70 * t, -0.05, 0.02 + 0.015 * sin(f * 0.22))
    if f < 258:
        t = (f - 108) / 150.0
        return (-6.10 + 1.00 * t, -0.05, 0.02 + 0.015 * sin(f * 0.20))
    # Desacelera de -5.10 até -4.60 (proa vai de -2.95 até -2.45)
    t = min(1.0, (f - 258) / 42.0)
    ease = 1.0 - (1.0 - t) ** 2
    return (-5.10 + 0.50 * ease, -0.05, 0.02 + 0.008 * sin(f * 0.16))

for f in [0, 54, 80, 108, 174, 258, 300, 342, 383]:
    bx, by, bz = barco_pos(f)
    move(barco, f, (bx, by, bz), z=-90, x=1.2 * sin(f * 0.15))

# Lascas de madeira voando em P02 (f58..f106)
for j in range(5):
    la = box(f'Lasca_{j}', (0, 0, -10), (0.042, 0.014, 0.008), 'd8aa6e/8a5e36', None)
    for k in range(3):
        t0 = 60 + k * 14 + j * 2
        if t0 < 105:
            bx0, by0, bz0 = barco_pos(t0)
            key(la, 'location', t0 - 1, (bx0, by0, -10))
            key(la, 'location', t0, (bx0 + 0.42, by0 + 0.05 * (j - 2), bz0 + 0.88))
            key(la, 'location', t0 + 8, (bx0 + 0.65 + 0.06 * j, by0 - 0.18 - 0.04 * j, bz0 + 0.52))
            key(la, 'location', t0 + 11, (bx0 + 0.65, by0, -10))

# Ondas e gotas NA ÁGUA AZUL REAL: bainha em x=-0.45 (q132) e salto de Musashi em x=-1.65 (q318)
def splash_rings(cx, cy, f_hit, n_rings=3):
    for n in range(n_rings):
        ring = line('Onda água', [(0.24 * cos(t), 0.18 * sin(t), 0) for t in np.linspace(0, 2 * pi, 20)],
                    0.016, '#f4efe0', None, cy=True)
        ring.location = (cx, cy, 0.046)
        for fr, sc_xy in [(f_hit - 1, 0.001), (f_hit + n * 4, 0.35), (f_hit + 12 + n * 5, 1.45), (f_hit + 24 + n * 5, 2.2), (f_hit + 30 + n * 5, 0.001)]:
            if fr <= 383:
                key(ring, 'scale', fr, (sc_xy, sc_xy, 1.0 if sc_xy > 0.01 else 0.001))

splash_rings(-0.45, 0.10, 132, 3)
splash_rings(-1.65, 0.00, 318, 3)

for j in range(12):
    gota = egg(f'Gota_{j}', (0, 0, -10), (0.022, 0.022, 0.038), '#fff6de', None, 8)
    for fr, dx, dz in [(317, 0, -10), (318, 0.06 * cos(j), 0.06), (324, 0.32 * cos(j * 1.6), 0.48), (332, 0.52 * cos(j * 1.6), 0.02), (334, 0, -10)]:
        key(gota, 'location', fr, (-1.65 + dx, 0.30 * sin(j * 1.6), dz))

# --- Animação dos Personagens ---
# KOJIRO em x=+0.55 (beira da praia seca/molhada, a 70 cm da água em x=-0.15), ang_z=-90° -> olha para -X!
for f in [0, 26, 53, 108, 132, 173, 174, 216, 257, 342, 383]:
    p_nome = 'Segurar' if f < 174 else 'Base'
    if f in (216, 257, 342, 383):
        p_nome = 'Segurar'
    pose(K, f, p_nome, (0.55, 0.00, 0.05), -90, head=(0, 3 if f < 174 else -2, 0))
    fechar_mao(K, f, 'R', 'pegar')
    fechar_mao(K, f, 'L', 'aberta' if 118 <= f <= 173 else 'pegar')

# MUSASHI no barco (ang_z=+90° -> olha para +X!) e saltando LIVRE DA PROA (proa acaba em x=-2.45) para x=-1.65!
for f in [0, 53]:
    pose(M, f, 'Sentar', (-7.10, -0.05, 0.16), 90)
for f in [54, 68, 82, 96, 107]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Sentar', (bx - 0.30, by, bz + 0.14), 90, head=(0, 12, 0))
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')
for f in [258, 280, 299]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Segurar', (bx + 1.45, by, bz + 0.28), 90, head=(0, 2, 0))
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')
for f, pos_m, p_m, lean_m in [
    (300, (-2.85, 0.00, 0.42), 'Passada de perfil', (0, 8, 0)),
    (309, (-2.20, 0.00, 0.56), 'Passada de perfil', (0, 10, 0)),
    (318, (-1.65, 0.00, 0.00), 'Agachar', (0, 12, 0)),
    (332, (-1.65, 0.00, 0.01), 'Em pé após esforço', (0, 2, 0)),
    (342, (-1.65, 0.00, 0.01), 'Segurar', (0, 0, 0)),
    (383, (-1.65, 0.00, 0.01), 'Segurar', (0, 0, 0)),
]:
    pose(M, f, p_m, pos_m, 90, head=(0, -2, 0), lean=lean_m)
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')

# --- Posição dos Props ---
# Nodachi na frente de Kojirō (x=+0.55 -> frente em x ~ +0.15..+0.25)
for f, pos_n, rot_n in [
    (0,   (0.28, 0.12, 0.94), (0, -76, 0)),
    (26,  (0.20, -0.04, 1.04), (0, -54, 0)),
    (53,  (0.16, -0.06, 1.08), (0, -34, 0)),
    (108, (0.16, -0.06, 1.08), (0, -34, 0)),
    (174, (0.18, -0.02, 1.02), (0, -38, 0)),
    (216, (0.16, -0.02, 1.04), (0, -34, 0)),
    (257, (0.16, -0.02, 1.06), (0, -32, 0)),
    (342, (0.18, -0.02, 1.04), (0, -34, 0)),
    (383, (0.18, -0.02, 1.04), (0, -34, 0)),
]:
    move(nodachi, f, pos_n, *rot_n)

# Bainha: em P01 a boca (z=0.90) fica exatamente na mão esquerda de Kojirō (x~0.18, y~0.14, z~0.94 -> 0mm de folga!);
# em P03 Kojirō arremessa/solta para -X caindo DENTRO DA ÁGUA AZUL em x=-0.45!
for f, pos_b, rot_b in [
    (0,   (0.26, 0.14, 0.92), (0, -76, 0)),
    (53,  (0.24, 0.16, 0.90), (0, -68, 0)),
    (108, (0.20, 0.16, 0.88), (0, -66, 0)),
    (118, (-0.05, 0.14, 0.72), (0, -74, 0)),
    (126, (-0.30, 0.12, 0.36), (0, -82, 0)),
    (132, (-0.45, 0.10, 0.04), (0, -89, 12)),
    (173, (-0.52, 0.12, 0.03), (0, -90, 20)),
    (174, (-0.52, 0.12, -5.0), (0, -90, 20)),
    (383, (-0.52, 0.12, -5.0), (0, -90, 20)),
]:
    move(bainha, f, pos_b, *rot_b)

# Remo entalhado (P02 no barco, P05 na proa, P06 saltando fora do barco, P07 em guarda frente a Kojirō)
for f in [54, 68, 82, 96, 107]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx + 0.02, by - 0.18, bz + 0.82), -72, 20, -25)
for f in [258, 280, 299]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx + 1.82, by - 0.04, bz + 1.02), 0, 32, 0)
for f, pos_r, rot_r in [
    (300, (-2.50, -0.06, 1.12), (0, 28, 0)),
    (309, (-1.85, -0.06, 1.26), (0, 24, 0)),
    (318, (-1.28, -0.06, 0.76), (0, 26, 0)),
    (332, (-1.28, -0.04, 0.94), (0, 30, 0)),
    (342, (-1.26, -0.02, 0.96), (0, 34, 0)),
    (383, (-1.25, -0.02, 0.98), (0, 36, 0)),
]:
    move(remo, f, pos_r, *rot_r)

# Faca curta (P02 raspando o remo)
for f, dy_s, dz_s in [(54, 0.08, 0.90), (68, 0.24, 0.86), (82, 0.08, 0.91), (96, 0.26, 0.85), (107, 0.10, 0.89)]:
    bx, by, bz = barco_pos(f)
    move(faca, f, (bx + 0.26, by + dy_s, bz + dz_s), -55, 18, 15)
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
for f in [0, 26, 53, 108, 174, 216, 257, 342, 383]:
    sc.frame_set(f)
    b.context.view_layer.update()
    p_mao_d = nodachi.matrix_world @ Vector((0, 0, 0.20))
    fd = ik(K, f, 'R', p_mao_d, (0.3, 0.3, -0.8))
    if f <= 108:
        # Segura perto do topo da bainha (z=0.18 na base perto da mão esquerda)
        p_mao_e = bainha.matrix_world @ Vector((0, 0, 0.18))
        fe = ik(K, f, 'L', p_mao_e, (-0.3, 0.3, -0.8))
    else:
        p_mao_e = nodachi.matrix_world @ Vector((0, 0, 0.06))
        fe = ik(K, f, 'L', p_mao_e, (-0.3, 0.3, -0.8))
    folgas.append(dict(frame=f, ator='KOJIRO', mao_D_mm=fd, mao_E_mm=fe))

for f in [54, 68, 82, 96, 107, 258, 280, 299, 300, 309, 318, 332, 342, 383]:
    sc.frame_set(f)
    b.context.view_layer.update()
    if f <= 107:
        p_mao_e = remo.matrix_world @ Vector((0, 0, 0.38))
        p_mao_d = faca.matrix_world @ Vector((0, 0, 0.06))
    else:
        p_mao_d = remo.matrix_world @ Vector((0, 0, 0.36))
        p_mao_e = remo.matrix_world @ Vector((0, 0, 0.12))
    fd = ik(M, f, 'R', p_mao_d, (0.3, 0.3, -0.8))
    fe = ik(M, f, 'L', p_mao_e, (-0.3, 0.3, -0.8))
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

# --- Traço de nanquim Freestyle (estilo desenhado/anime — camera-e-luz.md) ---
sc.render.use_freestyle = True
vl = sc.view_layers[0]
vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = radians(128)
while len(fs.linesets) > 0:
    fs.linesets.remove(fs.linesets[0])

def add_lineset(nome, cols, thickness, col_rgb=(0.078, 0.063, 0.086), crease=True):
    ls = fs.linesets.new(nome)
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_contour = True
    ls.select_crease = crease
    ls.select_by_collection = True
    if cols:
        grp = b.data.collections.new('FS_' + nome)
        for c in cols:
            for o in c.objects:
                if o.type == 'MESH' and o.name not in grp.objects:
                    grp.objects.link(o)
        ls.collection = grp
    st = ls.linestyle
    st.color = col_rgb
    st.thickness = thickness
    st.caps = 'ROUND'
    st.geometry_modifiers.new('Suavizar', 'TIP_REMOVER')

add_lineset('Herois', [col_K, col_M, m.co], 3.8, (0.078, 0.063, 0.086), crease=True)
col_fun = b.data.collections.get('Funashima')
if col_fun:
    add_lineset('Cenario', [col_fun], 1.6, (0.11, 0.14, 0.22), crease=False)

sc.frame_set(0)
sc.render.use_sequencer = False
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(
    filepath=str(cenas_dir / 'Musashi-Piloto.blend'),
    compress=True,
    relative_remap=True,
)
print('CENA v3 SALVA:', cenas_dir / 'Musashi-Piloto.blend', 'folgas:', len(folgas), flush=True)
