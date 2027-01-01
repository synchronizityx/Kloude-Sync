# What to say: Kloudray V1 and V2

Say it in your own words to Claude. The left side is an example, the right side is the setting it moves. Say how far: "a little", "a lot", "half as much", "make it 0.8".

**Start with the engine name**, so the right one is used:
- "Use **Kloudray V1**" for claymation and the painted NO WAY BACK look.
- "Use **Kloudray V2, pixel / comic / photoreal**" for everything else.

---

# KLOUDRAY V1 (OG Version)

Claymation, painted sci-fi and clean 3D. Still images only, except the one NO WAY BACK animation script.

## The look (quick: reuses the last render in most scenes)

| Say | Setting |
|---|---|
| "More painted" / "smoother, like clean 3D" | `paintv` (0 = clean, 0.55 = NO WAY BACK) |
| "Brighter" / "darker" | `ex` |
| "More glow around the lights" | `bl` |
| "Punchier contrast" | `con` |
| "Richer colours" / "more muted" | `sat` |
| "Darken the edges of the frame" | `vig` |
| "More / less grain" | `grain` |

## Camera

| Say | Setting |
|---|---|
| "Lower camera, looking up" / "bird's eye" | `cam`, `tgt` |
| "Zoom in" / "wider shot" | `fov` |
| "Tilt the horizon" | `up` |
| "Blur the background, focus on the ship" | `lens`, `focus` |

## Light and air

| Say | Setting |
|---|---|
| "Sunset light from the left" | `sun` (direction), `sunc` (colour and strength) |
| "Softer shadows" / "sharp shadows" | `sunr` |
| "Change the sky" (colours, clouds, glow, a moon or planet) | `env`, built with `sky()` and `disc()` |
| "Keep the lighting but dim the sky you can see" | `envcam` |
| "Thick fog", "mist on the ground", "blue haze" | `fog`, `fogh`, `fogy`, `fogc` |
| "Light beams in the fog" | `fogg`, `fogbox` |
| "Make that thing glow" | `e` on its material |
| "Light the room through the window" | `portal` |

## Materials

| Say | Setting |
|---|---|
| "Shinier" / "matte clay" | `rough`, `f0` |
| "Make it metal" | `metal` |
| "Fingerprints and lumps in the clay" | `bump`, `scale` |
| "Mottled colour" | second colour `b`, `contrast` |
| "See-through leaves, cloth or ice" | `trans` above 0 |
| "Clear water" | `trans` below 0 |
| "Striped rock layers" | `strat` |

## Things it can build

Posed people (simple, best as silhouettes), four placeholder aliens, robes, ships and a detailed cargo hauler (landing gear, ramp), beacons, consoles, screens, seats, crates, plants, rocks, terrain, jars, hats, awnings, icon overlays. Say "add", "remove", "move", "turn", "make bigger".

## Output

| Say | Setting |
|---|---|
| "Quick preview" | `--scale 0.3 --spp 24` |
| "Final quality" | `--scale 1` with the scene's own `--spp` |
| "Just redo the colours" | `--regrade` |

---

# KLOUDRAY V2

## Pick a style

| Say | You get |
|---|---|
| "Pixel art, 8-bit" | `--style pixel --preset 8bit`: 256 wide, fixed retro palette, 4 colours per tile |
| "Pixel art, 16-bit" | `--preset 16bit`: 320 wide, richer colour, dithering |
| "Modern pixel art" | `--preset hybrid`: 512 wide, soft glow |
| "Big chunky pixels" | `--preset chunky`: 160 wide |
| "Comic book" | `--style comic --preset color` |
| "Noir comic" | `--preset noir`: black and white, solid blacks, white scratch lines |
| "Old printed comic" | `--preset newsprint`: dots, off-register colour, action lines |
| "Loose sketch" | `--preset sketch` |
| "Realistic, modern indie game" | `--style photoreal --preset indie` |
| "Realistic, PS3 era" | `--preset ps3` |
| "Realistic, PS2 era" | `--preset ps2` |
| "Show this scene in every style" | Same scene, each `--style` |
| "Use this look on that scene" | `--save-look`, `--look` |

## Pixel Art levers

| Say | Lever |
|---|---|
| "Chunkier / finer pixels" | `grid` |
| "Fewer / more colours" | `colors` |
| "Use the fixed retro colours" / "pick colours from the scene" | `palette` |
| "Stricter 8-bit colour limits" | `tile_colors` |
| "More checker shading" / "no dithering" | `dither` |
| "Stronger outlines" / "no outlines" | `outline` |
| "Light the top edges" | `rim` |
| "Cooler shadows, warmer lights" | `hue_shift` |
| "More contrast", "more colour", "brighter" | `contrast`, `color`, `bright` |
| "Make the lamps glow" | `glow` |
| "Clean up stray pixels" / "leave it rough" | `clean` |
| "Cruder console colour" | `bits` |

## Comic Book levers

| Say | Lever |
|---|---|
| "Thicker / thinner ink" | `ink` |
| "Shakier hand" / "ruler-straight" | `wobble` |
| "More inner detail" / "outlines only" | `detail` |
| "More cross-hatching" / "no hatching" | `hatch` |
| "Tighter / looser hatch lines" | `hatch_gap` |
| "Heavier blacks" | `black` |
| "White lines in the black areas" | `scratch` |
| "More / fewer shading steps" | `bands` |
| "Black and white" / "louder colour" | `color` |
| "Black and white, but keep the red" (or gold, green, blue) | `color=0`, `spot` |
| "Flatter colour" / "more painted" | `flat` |
| "Print dots" | `dots` |
| "Off-register printing" | `misprint` |
| "More paper texture" | `paper` |
| "Action lines!" | `burst` |
| "No panel border" | `border` |
| "Brighter" | `bright` |
| "Softer lines in the distance" | `far_fade` |

## Photorealistic levers

| Say | Lever |
|---|---|
| "Older, blurrier console look" | `resolution` |
| "Lower-res / sharper textures" | `texture` |
| "Square texture pixels" | `blocky` |
| "Deeper bumps and dents" | `bumps` |
| "Wetter, glossier" / "duller" | `shine` |
| "Razor-sharp / soft shadows" | `sun_soft` |
| "Darker corners and contact shadows" | `corners` |
| "More bloom" | `glow` |
| "Hazy distance" | `haze` |
| "Brighter" / "don't auto-adjust the exposure" | `bright`, `auto` |
| "More contrast", "less colour" | `contrast`, `color` |
| "Brown PS3 grade", "teal", "green", "warm" | `grade` |
| "Crisper" | `sharpen` |
| "Old-console colour banding" | `color_steps` |

**Surfaces you can ask for by name:** concrete, peeling plaster, brick, painted metal with rust, rust, bare metal, wood boards, asphalt, flagstone, dirt, grass, rock, tiles, cloth, bark, light wear. "Rustier pipes", "swap the floor for brick" and "bigger tiles" all work.

## Every V2 style also takes the V1 camera, light, air and material requests

They belong to the scene, so they work the same way. V2 adds a straight-on camera: "make it a side-scroller view" or "make it isometric" (`ortho`).

## Filters

The slot works and any number can be stacked, but **no filters are built yet**. Once they exist: "add film grain", "sepia on top of the comic look", "stack monochrome and scanlines". To ask for one now: "build a sepia filter for V2".

## Output

| Say | Setting |
|---|---|
| "Quick preview" | `--quality draft` (under a minute for most scenes) |
| "Good" / "final" | `--quality good`, `--quality best` |
| "Cleaner, less noise" | `--spp` higher |
| "Same thing, another roll" | `--seed` |

## Full request, as an example

> Kloudray V2, comic, noir. A lighthouse on a cliff in a storm, low camera looking up. Heavy blacks, keep only the gold, thicker ink, no border. Draft first.

## Not possible yet

Video in V2, real-time or in-game rendering, importing 3D models, transparent PNGs or sprite sheets, close-up realistic people. Say "add it" and it can be planned.
