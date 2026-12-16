import sys
from pathlib import Path
import bpy as b

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio import configurar_gpu_cycles

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
de = int(args[0]) if len(args) > 0 else 0
ate = int(args[1]) if len(args) > 1 else 384
out_dir = Path(args[2]) if len(args) > 2 else Path(__file__).resolve().parent.parent / 'frames'
out_dir.mkdir(parents=True, exist_ok=True)

sc = b.context.scene
configurar_gpu_cycles(sc)
sc.cycles.samples = 7
sc.cycles.use_denoising = False
sc.render.resolution_x = 720
sc.render.resolution_y = 1280
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'

for f in range(de, ate):
    sc.frame_set(f)
    sc.render.filepath = str(out_dir / f'f{f:04d}.png')
    b.ops.render.render(write_still=True)
    if (f - de) % 8 == 0 or f == ate - 1:
        print(f'[render] {f}/{ate - 1}', flush=True)
