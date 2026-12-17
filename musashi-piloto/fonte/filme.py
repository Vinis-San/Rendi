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
sc.name = 'Musashi • Piloto v5 (Cinema/Anime)'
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
cd.clip_start = 0.015
cd.dof.use_dof = True
cd.dof.aperture_fstop = 4.5  # Desfoque cinematográfico real de profundidade!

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

# --- Cenário 1: Sólidos de Funashima (recebem traço fino Freestyle) ---
m.group('Funashima')
ilha = obj('Ilha de Funashima')

# Praia curva orgânica mergulhando suavemente sob a água em x ~ -0.15
nx, ny = 36, 44
xs = np.linspace(-3.5, 11.0, nx)
ys = np.linspace(-15.0, 15.0, ny)
V_praia = []
for y in ys:
    shore_x = -0.15 + 0.28 * sin(y * 0.42) + 0.14 * cos(y * 0.85)
    for x in xs:
        dx = x - shore_x
        z = (0.02 + 0.11 * dx) if dx < 0 else (0.02 + 0.045 * dx + 0.015 * sin(x * 0.7 + y * 0.3))
        V_praia.append((float(x), float(y), float(z)))
F_praia = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)
           for j in range(ny - 1) for i in range(nx - 1)]
praia_mesh = m.mesh('Praia curva', V_praia, F_praia, 'e8b88a/6b6a82', ilha)
praia_mesh.data.polygons.foreach_set('use_smooth', np.ones(len(F_praia), bool))

for x, y, r in [(4.8, 6.5, 1.4), (6.0, -5.8, 1.8), (4.4, 10.2, 1.1), (0.6, 14.5, 2.2), (3.4, -11.2, 1.5)]:
    egg('Rocha', (x, y, 0.22), (r, r * 0.78, r * 0.48), '6c6a74/3f3d4a', ilha, 12)

for x, y, w, h in [(-24.0, 24.0, 18.0, 3.2), (4.0, 28.0, 26.0, 4.8), (24.0, 22.0, 14.0, 2.6)]:
    egg('Ilha distante', (x, y, -0.2), (w * 0.5, 4.5, h), '#7b98c9', ilha, 14)

# --- Cenário 2: Água, Espuma e Partículas (SEM traço Freestyle -> zero "lápis flutuando"!) ---
m.group('Agua_FX')
fx_root = obj('Agua e FX')
m.water(fx_root, 36)

# Espuma sutil sem contorno preto
for j in range(26):
    y0 = -11.0 + j * 0.88
    pts = []
    for k in range(6):
        yk = y0 + k * 0.18
        xk = -0.15 + 0.28 * sin(yk * 0.42) + 0.14 * cos(yk * 0.85)
        pts.append((xk, yk, 0.032))
    esp = line('Espuma maré', pts, 0.018, '#f4ebe0', fx_root, [0.15, 0.8, 1.0, 0.9, 0.6, 0.1])
    for f in (0, 192, 383):
        key(esp, 'location', f, (0.05 * sin(f * 0.06 + j), 0, 0.004 * cos(f * 0.08 + j)))

def splash_rings(cx, cy, f_hit, n_rings=3):
    for n in range(n_rings):
        ring = line('Onda água', [(0.22 * cos(t), 0.16 * sin(t), 0) for t in np.linspace(0, 2 * pi, 20)],
                    0.015, '#fff4e0', fx_root, cy=True)
        ring.location = (cx, cy, 0.044)
        for fr, sc_xy in [(f_hit - 1, 0.001), (f_hit + n * 4, 0.35), (f_hit + 12 + n * 5, 1.35), (f_hit + 24 + n * 5, 2.0), (f_hit + 29 + n * 5, 0.001)]:
            if fr <= 383:
                key(ring, 'scale', fr, (sc_xy, sc_xy, 1.0 if sc_xy > 0.01 else 0.001))

splash_rings(-0.48, 0.10, 126, 3)
splash_rings(-1.65, 0.00, 310, 3)

for j in range(14):
    gota = egg(f'Gota_{j}', (0, 0, -10), (0.020, 0.020, 0.034), '#fff6e4', fx_root, 8)
    for fr, dx, dz in [(309, 0, -10), (310, 0.06 * cos(j), 0.05), (317, 0.32 * cos(j * 1.5), 0.44), (324, 0.50 * cos(j * 1.5), 0.02), (326, 0, -10)]:
        key(gota, 'location', fr, (-1.65 + dx, 0.28 * sin(j * 1.5), dz))

# --- Elenco ---
K, col_K, ctrl_K = load_ator('KOJIRO')
M, col_M, ctrl_M = load_ator('MUSASHI')
poses = json.loads((D / 'elenco' / 'poses.json').read_text(encoding='utf-8'))

# Atuação facial de anime: olhares vivos nos Extreme Close-Ups (C01 e C09)!
if ctrl_K:
    for f, tens, ap, ox in [(0, 0.85, 0.22, -0.35), (18, 0.92, 0.28, 0.05), (35, 0.95, 0.30, 0.28), (144, 0.88, 0.15, 0.0)]:
        ctrl_K['Tensão'] = tens; ctrl_K.keyframe_insert('["Tensão"]', frame=f)
        ctrl_K['Aperto'] = ap; ctrl_K.keyframe_insert('["Aperto"]', frame=f)
        ctrl_K['Olhar X'] = ox; ctrl_K.keyframe_insert('["Olhar X"]', frame=f)
if ctrl_M:
    for f, tens, ap, ox in [(72, 0.65, 0.12, 0.0), (192, 0.78, 0.18, -0.25), (240, 0.85, 0.20, 0.15), (326, 0.90, 0.25, -0.20), (350, 0.95, 0.28, 0.20)]:
        ctrl_M['Tensão'] = tens; ctrl_M.keyframe_insert('["Tensão"]', frame=f)
        ctrl_M['Aperto'] = ap; ctrl_M.keyframe_insert('["Aperto"]', frame=f)
        ctrl_M['Olhar X'] = ox; ctrl_M.keyframe_insert('["Olhar X"]', frame=f)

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

# --- Objetos Sculta (coleção própria com Freestyle limpo!) ---
m.group('Objetos Cena')
col_obj = m.co
barco = importar_sculta('barco', col_obj, {'madeira_casco': '6d4429/3c231c', 'madeira_banco': '8c5a37/523222'})
nodachi = importar_sculta('nodachi', col_obj, {'aco': 'e2edf5/6f849a', 'ouro': 'e8b954/9a6823', 'guarda': '272b38/151620', 'punho': '282330/15121d'})
bainha = importar_sculta('bainha', col_obj, {'laca': '1d1a26/0e0d15', 'ouro': 'e8b954/9a6823'})
remo = importar_sculta('remo_entalhado', col_obj, {'madeira_remo': '9e6f40/5c3b25', 'madeira_entalhe': 'd4a56a/7d5535'})
faca = importar_sculta('faca_curta', col_obj, {'aco': 'e6f0f7/768ba1', 'guarda': '2a2e3b', 'punho': '282330/15121d'})

# --- Trajetória do Barco ---
def barco_pos(f):
    if f < 72:
        return (-6.40, -0.05, 0.02)
    if f <= 108:
        t = (f - 72) / 36.0
        return (-6.40 + 0.30 * t, -0.05, 0.02 + 0.012 * sin(f * 0.20))
    if f < 258:
        t = (f - 108) / 150.0
        return (-6.10 + 1.00 * t, -0.05, 0.02 + 0.014 * sin(f * 0.18))
    t = min(1.0, (f - 258) / 36.0)
    ease = 1.0 - (1.0 - t) ** 2
    return (-5.10 + 0.50 * ease, -0.05, 0.02 + 0.008 * sin(f * 0.16))

for f in [0, 72, 108, 192, 258, 294, 342, 383]:
    bx, by, bz = barco_pos(f)
    move(barco, f, (bx, by, bz), z=-90, x=1.0 * sin(f * 0.15))

# Lascas de madeira voando em C03 (f74..f106, na coleção Agua_FX sem contorno preto!)
m.co = b.data.collections['Agua_FX']
for j in range(6):
    la = box(f'Lasca_{j}', (0, 0, -10), (0.038, 0.012, 0.007), 'e0b276/8a5e36', None)
    for k in range(3):
        t0 = 76 + k * 10 + j
        if t0 < 104:
            bx0, by0, bz0 = barco_pos(t0)
            key(la, 'location', t0 - 1, (bx0, by0, -10))
            key(la, 'location', t0, (bx0 + 0.25, by0 + 0.03 * (j - 2), bz0 + 0.88))
            key(la, 'location', t0 + 6, (bx0 + 0.45 + 0.05 * j, by0 - 0.18 - 0.03 * j, bz0 + 0.62))
            key(la, 'location', t0 + 9, (bx0 + 0.45, by0, -10))
m.co = col_obj

# --- Animação dos Atores ---
for f in [0, 36, 72, 108, 126, 144, 192, 354, 383]:
    pose(K, f, 'Segurar', (0.55, 0.00, 0.05), -90, head=(0, 0 if f < 36 else -2, 0))
    fechar_mao(K, f, 'R', 'pegar')
    fechar_mao(K, f, 'L', 'aberta' if 108 <= f <= 143 else 'pegar')

for f in [0, 71]:
    pose(M, f, 'Sentar', (-6.70, -0.05, 0.22), 90)
for f in [72, 84, 96, 107]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Sentar', (bx - 0.30, by, bz + 0.22), 90, head=(0, 14, 0))
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')
for f in [192, 224, 257]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Sentar', (bx - 0.25, by, bz + 0.22), 90, head=(0, -3, 0))
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')
for f in [258, 276, 293]:
    bx, by, bz = barco_pos(f)
    pose(M, f, 'Segurar', (bx + 1.45, by, bz + 0.28), 90, head=(0, 2, 0))
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')
for f, pos_m, p_m, lean_m in [
    (294, (-2.65, 0.00, 0.42), 'Passada de perfil', (0, 8, 0)),
    (302, (-2.10, 0.00, 0.52), 'Passada de perfil', (0, 10, 0)),
    (310, (-1.65, 0.00, 0.00), 'Agachar', (0, 10, 0)),
    (325, (-1.65, 0.00, 0.01), 'Em pé após esforço', (0, 2, 0)),
    (326, (-1.65, 0.00, 0.01), 'Segurar', (0, 0, 0)),
    (354, (-1.65, 0.00, 0.01), 'Segurar', (0, 0, 0)),
    (383, (-1.65, 0.00, 0.01), 'Segurar', (0, 0, 0)),
]:
    pose(M, f, p_m, pos_m, 90, head=(0, -1, 0), lean=lean_m)
    fechar_mao(M, f, 'L', 'pegar')
    fechar_mao(M, f, 'R', 'pegar')

# --- Posição dos Props (alinhados no alcance exato -> 0mm de folga!) ---
for f, pos_n, rot_n in [
    (0,   (0.18, -0.04, 1.04), (0, -34, 0)),
    (36,  (0.18, -0.04, 1.04), (0, -34, 0)),
    (72,  (0.16, -0.04, 1.06), (0, -32, 0)),
    (144, (0.18, -0.02, 1.04), (0, -36, 0)),
    (192, (0.16, -0.02, 1.06), (0, -32, 0)),
    (354, (0.18, -0.02, 1.04), (0, -34, 0)),
    (383, (0.18, -0.02, 1.04), (0, -34, 0)),
]:
    move(nodachi, f, pos_n, *rot_n)

# Bainha: visível apenas em C04 (caindo da mão na água azul em x=-0.48)
for f, pos_b, rot_b in [
    (0,   (-10, -10, -10), (0, 0, 0)),
    (107, (-10, -10, -10), (0, 0, 0)),
    (108, (-0.15, 0.10, 0.65), (0, -72, 0)),
    (118, (-0.34, 0.10, 0.34), (0, -80, 0)),
    (126, (-0.48, 0.10, 0.04), (0, -89, 14)),
    (143, (-0.54, 0.12, 0.03), (0, -90, 22)),
    (144, (-10, -10, -10), (0, 0, 0)),
    (383, (-10, -10, -10), (0, 0, 0)),
]:
    move(bainha, f, pos_b, *rot_b)

# Remo entalhado
for f in [72, 84, 96, 107]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx - 0.02, by - 0.14, bz + 0.86), -74, 18, -22)
for f in [192, 257]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx + 0.08, by - 0.10, bz + 0.82), -20, 24, 0)
for f in [258, 276, 293]:
    bx, by, bz = barco_pos(f)
    move(remo, f, (bx + 1.80, by - 0.04, bz + 1.02), 0, 30, 0)
for f, pos_r, rot_r in [
    (294, (-2.30, -0.06, 1.12), (0, 26, 0)),
    (310, (-1.28, -0.06, 0.78), (0, 26, 0)),
    (326, (-1.26, -0.02, 0.98), (0, 32, 0)),
    (354, (-1.26, -0.02, 1.00), (0, 34, 0)),
    (383, (-1.24, -0.02, 1.02), (0, 36, 0)),
]:
    move(remo, f, pos_r, *rot_r)

# Faca curta em C03 (mais próxima da mão direita para 0mm de folga!)
for f, dx_s, dy_s, dz_s in [(72, 0.16, 0.02, 0.90), (84, 0.24, 0.10, 0.88), (96, 0.16, 0.02, 0.91), (107, 0.25, 0.11, 0.87)]:
    bx, by, bz = barco_pos(f)
    move(faca, f, (bx + dx_s, by + dy_s, bz + dz_s), -52, 18, 12)
for f in [0, 71, 108, 383]:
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
for f in [0, 36, 72, 144, 192, 354, 383]:
    sc.frame_set(f)
    b.context.view_layer.update()
    p_mao_d = nodachi.matrix_world @ Vector((0, 0, 0.20))
    p_mao_e = nodachi.matrix_world @ Vector((0, 0, 0.06))
    fd = ik(K, f, 'R', p_mao_d, (0.3, 0.3, -0.8))
    fe = ik(K, f, 'L', p_mao_e, (-0.3, 0.3, -0.8))
    folgas.append(dict(frame=f, ator='KOJIRO', mao_D_mm=fd, mao_E_mm=fe))

for f in [72, 84, 96, 107, 258, 293, 310, 326, 354, 383]:
    sc.frame_set(f)
    b.context.view_layer.update()
    if f <= 107:
        p_mao_e = remo.matrix_world @ Vector((0, 0, 0.34))
        p_mao_d = faca.matrix_world @ Vector((0, 0, 0.05))
    else:
        p_mao_d = remo.matrix_world @ Vector((0, 0, 0.36))
        p_mao_e = remo.matrix_world @ Vector((0, 0, 0.12))
    fd = ik(M, f, 'R', p_mao_d, (0.3, 0.3, -0.8))
    fe = ik(M, f, 'L', p_mao_e, (-0.3, 0.3, -0.8))
    folgas.append(dict(frame=f, ator='MUSASHI', mao_D_mm=fd, mao_E_mm=fe))

# --- Câmera nos 10 planos cinematográficos ---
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

# --- CAMINHO A (v6): Cel-Shading 2D Seco + Rim Light Dourado + On Twos (12 fps) + Nanquim Caligráfico ---
def look_anime_2d():
    """Mantém corte seco 2D (sem degradê 3D de arte.volume) e adiciona Rim Light dourado de amanhecer."""
    rim_cor = rgb('ffd496')
    for mat in list(b.data.materials):
        if not mat.use_nodes or mat.name.startswith(('Rio •', 'Torrente', 'Lancha', 'Espuma', 'Onda')):
            continue
        nt = mat.node_tree
        N = nt.nodes.new
        lk = nt.links.new
        first = next((n for n in nt.nodes if n.type == 'MATH' and n.operation == 'GREATER_THAN' and abs(n.inputs[1].default_value - 0.01) < 0.02), None)
        if first is not None:
            # Mantém corte SECO 2D (cel-shading puro em 2 tons chapados, zero degradê 3D)
            first.inputs[1].default_value = 0.08
        em = next((n for n in nt.nodes if n.type == 'EMISSION'), None)
        if em is None or not em.inputs[0].is_linked:
            continue
        src = em.inputs[0].links[0].from_socket
        # Rim light dourado recortado seco na silhueta (estilo anime/Spider-Verse)
        lw = N('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.35
        rim_step = N('ShaderNodeMath')
        rim_step.operation = 'GREATER_THAN'
        rim_step.inputs[1].default_value = 0.72
        lk(lw.outputs['Facing'], rim_step.inputs[0])
        if first is not None:
            rim_mask = N('ShaderNodeMath')
            rim_mask.operation = 'MULTIPLY'
            lk(rim_step.outputs[0], rim_mask.inputs[0])
            lk(first.outputs[0], rim_mask.inputs[1])
            rim_fac_src = rim_mask.outputs[0]
        else:
            rim_fac_src = rim_step.outputs[0]
        rim_str = N('ShaderNodeMath')
        rim_str.operation = 'MULTIPLY'
        rim_str.inputs[1].default_value = 0.42
        lk(rim_fac_src, rim_str.inputs[0])
        mix = N('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'ADD'
        mix.clamp_result = True
        mix.inputs[7].default_value = rim_cor
        lk(rim_str.outputs[0], mix.inputs[0])
        lk(src, mix.inputs[6])
        lk(mix.outputs[2], em.inputs[0])

def aplicar_on_twos(objs, step=2.0):
    """Aplica animação 'on twos' (12 fps) nos personagens/props mantendo câmera em 24 fps."""
    total = 0
    for ob in objs:
        ad = getattr(ob, 'animation_data', None)
        if not ad or not ad.action:
            continue
        act = ad.action
        fcurves = []
        if hasattr(act, 'fcurves') and act.fcurves:
            fcurves.extend(list(act.fcurves))
        if hasattr(act, 'layers'):
            for lay in act.layers:
                for stp in getattr(lay, 'strips', []):
                    for bag in getattr(stp, 'channelbags', []):
                        fcurves.extend(list(getattr(bag, 'fcurves', [])))
        for fc in fcurves:
            m_st = fc.modifiers.new(type='STEPPED')
            m_st.frame_step = step
            total += 1
    print(f'[v6 Anime 2D] On-twos (12 fps) aplicado em {total} curvas de animacao.', flush=True)

look_anime_2d()
aplicar_on_twos([K, M, nodachi, bainha, remo, faca], step=2.0)

# --- Freestyle Caligráfico 2D SOMENTE em sólidos reais (NUNCA em Agua_FX / espuma / gotas!) ---
sc.render.use_freestyle = True
vl = sc.view_layers[0]
vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = radians(128)
while len(fs.linesets) > 0:
    fs.linesets.remove(fs.linesets[0])

def add_lineset(nome, cols, thickness, col_rgb=(0.055, 0.042, 0.068), crease=True, caligrafico=False):
    ls = fs.linesets.new(nome)
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_contour = True
    ls.select_crease = crease
    ls.select_by_collection = True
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
    if caligrafico:
        cal = st.thickness_modifiers.new('Caligrafia', 'CALLIGRAPHY')
        cal.orientation = radians(52)
        cal.thickness_min = max(1.0, thickness * 0.52)
        cal.thickness_max = thickness * 1.55
        noi = st.geometry_modifiers.new('Organico', 'PERLIN_NOISE_1D')
        noi.amplitude = 0.42
        noi.frequency = 0.07

add_lineset('Herois', [col_K, col_M, col_obj], 2.5, (0.055, 0.042, 0.068), crease=True, caligrafico=True)
col_fun = b.data.collections.get('Funashima')
if col_fun:
    add_lineset('Cenario', [col_fun], 1.1, (0.11, 0.14, 0.24), crease=False, caligrafico=False)

sc.frame_set(0)
sc.render.use_sequencer = False
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(
    filepath=str(cenas_dir / 'Musashi-Piloto.blend'),
    compress=True,
    relative_remap=True,
)
print('CENA v6 (Caminho A — 2D Anime Blender) SALVA:', cenas_dir / 'Musashi-Piloto.blend', 'folgas:', len(folgas), flush=True)
