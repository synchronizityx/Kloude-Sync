# SCUZZY SIMULATOR

**Run. Jump. Spray. Heal.** A silly 2D water-blaster superhero game where you cure screen-addicted zombies instead of killing them.

> “We’ve confirmed the condition is infectious. Unfortunately, it’s also connectious.”

**Status:** raw idea. Concept art only, not real gameplay and not a locked art direction.

Start with [HANDOFF.md](HANDOFF.md): original notes, game loop, enemy classes, the FI guardrails and open decisions.

## Images

| Clay street: Infectious Connectious | The Algorithm's Nest (no people) |
|---|---|
| ![Clay street](images/sz01_clay_street.png) | ![Algorithm's Nest](images/sz02_algorithm_nest.png) |

Both are 2560x1440.

## Render them again

The scenes use the shared engine in [`no-way-back`](../no-way-back). Its README lists the requirements.

```bash
cd no-way-back && ./build.sh && cd ..
python3 scuzzy-simulator/scenes/sz02_algorithm_nest.py --scale 0.4 --spp 20 --out preview.png   # quick preview
python3 scuzzy-simulator/scenes/sz01_clay_street.py --spp 56 --out sz01.png                     # as published
python3 scuzzy-simulator/scenes/sz02_algorithm_nest.py --spp 64 --out sz02.png                  # as published
```

Full size took roughly 15 to 25 minutes each on 2 cores. Add `--regrade` with the same `--out` to redo only the colour after a render.

The lettering needs the Archivo Black font. If it is somewhere else on your machine, set `SCUZZY_FONT=/path/to/ArchivoBlack-Regular.ttf`.

## Notes for the next scene

- **Look:** chunky clay toys, glossy slime, small depth of field. The painterly filter used for NO WAY BACK is off.
- **Colour rule:** warm daylight and cyan water mean clean; purple and pink mean infected.
- **Strengths:** screens, cables, slime, props and environments. Characters work best as simple toys.
- **Fog gotcha:** uniform fog with no `fogbox` goes on forever and absorbs all the sunlight. Always give it a box when using a sun.
- **Water gotcha:** any glow (`e`) on a material turns it into a flat light source, so keep water at zero glow.

No license has been chosen, so normal copyright rules apply.
