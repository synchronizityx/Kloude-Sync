# Rendering pipeline

Scene numbers below (01, 02, g05, s2_09...) are NO WAY BACK scenes in [`no-way-back/scenes`](../../no-way-back/scenes), where this engine started. `build/NN.*` files go to the build folder of the project being rendered.

```
<project>/scenes/NN.py -> geometry + materials + lights -> build/NN.scn (binary)
             -> kloudray/build/pathtracer -> build/NN.raw (HDR colour, depth, normals)
             -> kloudray/post.py -> PNG
kloudray/build/volume -> HDR gas environments (NO WAY BACK: all of scene 01; the window view in 02)
```

## Raymarcher: `src/volume.cpp`

- Steps through a procedural density field and accumulates light and absorption.
- Mode 1, gas canyon: perspective view, a warm light deep in the gap and a cold light from upper left. Each has its own short shadow march.
- Mode 2, cosmic web: distorted 3D cell walls, stored as an equirectangular image. Only the part in front of the window is filled.
- Cameras, lights and colours are constants in the source.

## Path tracer: `src/pathtracer.cpp`

- Triangles in a bounding volume hierarchy built with a binned surface-area heuristic. Multithreaded by row.
- Multi-bounce lighting with direct light sampling at every hit.
- Lights: a sun with adjustable size, any glowing triangle, an environment image, and one optional rectangular "portal" that aims environment sampling through a window.
- Fog: uniform or thinning with height, optionally limited to a box, with forward or backward scattering.
- Camera: field of view, image shift, thin-lens depth of field.
- The same scene, scale and sample count gives the same result each time on the same build, because each pixel has its own random seed.

**Shortcuts:** bright indirect samples are clamped, which removes speckles but loses a little light. There is no multiple importance sampling, so small lights seen in glossy surfaces can be noisy.

## Materials

Two blended colours, roughness, reflectance at normal incidence, metal on/off, glow, and a noise layer that drives colour variation, bumps and layered strata. Three special cases sit on top of that:

- `trans` above 0: a thin sheet that lets light through, for leaves, petals, cloth and ice.
- `trans` below 0: clear water that reflects, bends the view and tints with depth. It casts no shadow and has no caustics. Use it only on flat, level surfaces.
- `strat=2`: banded rock. The material and the three registered after it alternate by height.

No image textures, solid glass or true subsurface scattering.

## Geometry: `kloudray/scene.py`, `kloudray/figures.py`

- Boxes with bevels, tubes, cylinders, lathed shapes, convex hulls, quads and raw meshes.
- `Scene.sdf()` turns any distance function into a mesh with marching cubes. The towers in scene 04, the blanket in 03 and all people use it.
- `human()` takes positions for pelvis, chest, head, hands and feet and solves the elbows and knees. Optional rounded suit and backpack. Figures are featureless on purpose. `outfit=` colours clothing, hair, skin and pack separately.
- `kloudray/props.py` holds plants, rocks, terrain, skies, jars, hats, awnings, four placeholder alien body types and one placeholder ship. `Scene.sub()` and `Scene.add()` build a prop once and place many copies.

## Denoising

A non-local means filter in the path tracer, guided by measured noise plus surface colour, normal and depth. It runs automatically and has no command-line switch. At low sample counts it leaves a visible swirl texture once the painterly filter is applied.

## Postprocessing: `kloudray/post.py`

Bloom, filmic tone curve, anisotropic Kuwahara filter (the brush-like look), sharpening, vignette, saturation, contrast, grain. Scene 01's ship and trail, scene 05's blowing dust, and the motion streaks in 07 and s2_09, are 2D additions at this stage.

# Is it reusable?

**Partly.** The path tracer and Python scene library are a real general-purpose tool for still images: every scene except 01 shares them. The raymarcher is specialised: it knows two environments, and a new one means editing C++. The scene scripts are one-offs.

| Component | Reusable for | Status |
|---|---|---|
| Path tracer + `Scene` | Promo art, key art, 2D game backgrounds | Working, used for both games |
| `props.py` plants, rocks, skies, terrain | New landscapes, painted game backgrounds | Working, used across the second set |
| `alien()` and `ship()` | Staging and scale only | Placeholder designs, meant to be replaced by Jonathan's own |
| `human()` figures | Crowd and silhouette staging, pose reference | Working; too plain for close-ups |
| SDF-to-mesh, noise | Procedural rocks, terrain, props | Working; no mesh export written |
| Post filters | Giving any image the same painted grade | Working on any float RGB array |
| `volume.cpp` | More views of the same two environments | Specialised |
| Depth and normal output | Parallax layers, relighting, compositing | Written to file; the scenes use only colour, so treat as experimental |

**Not implemented:** real-time rendering, GPU support, animation, model import (OBJ, glTF), mesh export, transparent PNG or sprite-sheet output, image textures, an editor. It is not a game engine, and it cannot run inside the game. Its practical role there is making backgrounds and stills ahead of time.
