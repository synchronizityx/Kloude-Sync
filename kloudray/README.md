# KLOUDRAY

The shared engine behind the concept art in this repo. You describe a 3D scene in Python, and a C++ path tracer renders it to a finished still image by following rays of light. It runs on the CPU, and no GPU is used.

It is **not** a game engine, a video generator or an AI image model. It makes backgrounds, key art and stills ahead of time.

**Used by:** [NO WAY BACK](../no-way-back) (painterly sci-fi) and [SCUZZY SIMULATOR](../scuzzy-simulator) (claymation toys).

## Set up

You need a C++17 compiler (g++ or clang++) and Python 3.

```bash
pip install -r kloudray/requirements.txt
kloudray/build.sh          # compile once per machine
```

Then run any scene from any project:

```bash
python3 no-way-back/scenes/g01_ship.py --scale 0.3 --spp 24
python3 scuzzy-simulator/scenes/sz02_algorithm_nest.py --scale 0.4 --spp 20
```

| Option | Meaning |
|---|---|
| `--scale` | 1 = 2560x1440, 0.3 = 768x432 |
| `--spp` | Samples per pixel. More is cleaner and slower. |
| `--out` | Output PNG path |
| `--regrade` | Reuse the last render and redo only the colour grade (Scuzzy scenes, and NO WAY BACK from 06 onward) |

Working files and default output go to the `build/` folder of the project that owns the scene. Set `KLOUDRAY_WORK` to send them somewhere else.

## Where renders go

Renders and videos stay on your machine. The repo's `.gitignore` skips images, videos and working files, so a normal commit never picks them up. The pictures already in the repo stay. To add a new one on purpose, use `git add -f picture.png`. Files a playable game needs go in a folder named `game-assets`, which is not skipped.

## Start a new game

Make `my-game/scenes/first.py`:

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))
from kloudray import *
from kloudray.cli import options

N = "first"
opt = options(N, 32)
s = Scene()
s.mat("floor", (.8, .5, .3), rough=.6)
s.mat("toy", (.1, .6, .8), rough=.1)
s.box((0, -.1, 0), (6, .1, 6), "floor")
ball(s, (0, 1, 0), 1.0, "toy", 48)
E, D = sky((.9, .8, .7), (.2, .45, .9), (.5, .8, .4))
shoot(s, opt, N, paintv=0, cam=(0, 2.2, 8), tgt=(0, 1, 0), fov=35, env=E, sun=(.5, .8, .4), sunc=(5, 4.4, 3.6))
```

`paintv` sets the look: 0 is clean 3D, and about 0.55 is the painted NO WAY BACK style.

## Layout

| Path | What it is |
|---|---|
| `src/pathtracer.cpp` | Path tracer, fog, lights, materials, denoiser |
| `src/volume.cpp` | Gas-cloud raymarcher with two built-in NO WAY BACK environments |
| `kloudray/scene.py` | Materials, meshes, primitives, SDF-to-mesh, scene file writer |
| `kloudray/figures.py` | Posable human figures, plus `limbs()` for creatures and objects |
| `kloudray/props.py` | Terrain, skies, plants, rocks, placeholder aliens and ship, small props |
| `kloudray/tech.py` | Panelled hulls, detailed ship, beacon, consoles, screens, crates |
| `kloudray/noise.py`, `post.py`, `hud.py` | Procedural noise; bloom, tone map and paint filter; icon overlays |
| `kloudray/engine.py`, `cli.py` | Run the C++ programs; command-line options |
| `docs/PIPELINE.md` | How each stage works, limits, and what is reusable |

The Scuzzy toy characters, clay letters and pixel screens live in the Scuzzy scene scripts, not in the engine.

## Things that will bite you

- **Fog and sun:** uniform fog without a `fogbox` goes on forever and absorbs all the sunlight.
- **Glow:** any glow (`e`) on a material turns it into a flat light source with no shading. Keep water and slime at zero.
- **Left and right:** when the camera looks toward +z, +x is image **left**. Look toward -z and +x is on the right.
- **People:** `human()` is fine for silhouettes and crowds, too plain for close-ups. Screens, cables, slime, rocks and machines are where it shines.

## Tested on

Linux x86-64 with g++ and Python 3. macOS, Windows and ARM have not been tested. The C++ uses only the standard library, so macOS should need little or no change; on Windows use WSL. `build.sh` tunes the programs to the machine that built them, so rebuild on each machine.

### What was tested, originally (NO WAY BACK)

- Version 1 (scenes 01 to 05) was unpacked into an empty folder, compiled and previewed at 0.3 scale.
- Scenes 06 onward were rendered at full size directly from the scripts here.
- The full-size images for 01 to 05 were rendered just before the code was split into modules. The packaged versions were checked at preview size only.
- Two path-tracer runs on the same scene gave byte-identical output.

Environment: Ubuntu 24.04, g++ 13.3, Python 3.13, numpy 2.5.3, scipy 1.18.1, scikit-image 0.26, OpenCV 5.0, numba 0.68.1. Other versions were not tried. Full-size renders took roughly 5 to 20 minutes each on 2 shared cores.

No license has been chosen, so normal copyright rules apply.
