# What to say: Kloudray V1, V2, V2.1, V2.2 and V2.22

Say it in your own words to Claude. The left side is an example, the right side is the setting it moves. Say how far: "a little", "a lot", "half as much", "make it 0.8".

**Start with the engine name**, so the right one is used:
- "Use **Kloudray V2.1**" plus a style name for anything new. It has every V2 style too.
- "Use **Kloudray V1**" or "**V2**" only to re-make or match a picture made with them. Both are locked and never change.

**The short version.** Name a style, describe the scene, say "draft first":

| Say | Style |
|---|---|
| "Pixel" | Retro 8-bit and 16-bit, with real limits |
| "Pixel Enhanced" | A 16-bit game without the limits |
| "Pixel Pro" | Modern indie pixel art with 3D light |
| "Clay Basic" | The OG V1 look |
| "Clay Enhanced" | Fingerprints, lumps, soft studio light |
| "Clay Pro" | Feature-film stop motion |
| "Comic" | Ink, hatching, noir |
| "PhotoReal Basic" | PS2 to modern indie |
| "PhotoReal Pro" | Film still |
| "Abstract" | Surreal, quantum, spirit realm |
| "Santa" | Collectible Christmas village |
| "Anime Basic" | Cel shading on painted backgrounds |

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

# KLOUDRAY V2.2: game assets

Start with "Use **Kloudray V2.2**". It has every style below, plus two that make things a game can use. Full guide: [FACTORY.md](FACTORY.md).

| Say | You get |
|---|---|
| "Start a game project called Lantern Town" | A project that remembers its look, people and assets |
| "Make a character named Pip: mustard coat, ginger ponytail, beanie" | A saved character with a reference picture |
| "Make Pip run, jump and climb" | Sprite sheets and single frames, see-through |
| "Give Pip a sword" / "take it away" | Same Pip, new revision. Old art stays |
| "Is Milo still the same?" | Redraws him and compares with his saved picture |
| "A three stage forest" / "a cave at night" | Empty backgrounds in five layers, ready for parallax |
| "Forest ground tiles and platforms" | Tiles that join on every side |
| "A door, a chest, some coins and gems" | Objects and pickups in the same scale |
| "An inventory pack with ten items" | Ten items, icons and one atlas |
| "Explosion, smoke, fireball, splash" | Effect animations |
| "A menu panel, buttons and a health bar" / "a font" | Menu parts, clay letters |
| "Export the pack" | One ZIP for Godot or any engine |
| "Draft first" / "final quality" | `--quality draft`, `standard`, `high` |
| "Make it real pixel art" (when starting a project) | `--look pixel16` |
| "Moonlit / sunbaked / frosty colours" (when starting a project) | `--theme` |

## Sprite (`--style sprite`)

Presets: "storybook clay" `--preset storybook`, "bold cartoon" `--preset ink`, "soft, no lines" `--preset soft`, "pixel art" `--preset pixel16`.

| Say | Lever |
|---|---|
| "Painted" / "real pixels" | `look` |
| "Flatter, more cartoon" / "softer shading" | `bands` |
| "Thicker outline" / "no outline" | `outline` |
| "Fewer lines inside" | `inner` |
| "Light the edges" | `rim` |
| "Glossier" | `shine` |
| "Darker shadow side" | `shade` |
| "Brighter", "more contrast", "richer colour", "more glow" | `bright`, `contrast`, `color`, `glow` |

## Scene (`--style scene`)

Presets: "normal stage" `--preset stage`, "crisp" `--preset crisp`, "dreamy" `--preset dreamy`.

| Say | Lever |
|---|---|
| "Mistier distance" | `mist` |
| "Softer brush" | `soft` |
| "Flatter shading" | `bands` |
| "Outline everything" | `outline`, `inner` |
| "Light the edges" | `rim` |
| "Darker shadow side" | `shade` |
| "Brighter", "more contrast", "richer colour", "more glow" | `bright`, `contrast`, `color`, `glow` |

---

# KLOUDRAY V2.1

In every style: "brighter" is `bright`, "more contrast" is `contrast`, "richer colour" is `color`, "more glow" is `glow`.

## Pixel Art Enhanced (`--style pixel-enhanced`)

Presets: "bright and colourful" `--preset vivid`, "dark and atmospheric" `--preset moody`, "crisp, no atmosphere" `--preset clean`.

| Say | Lever |
|---|---|
| "Chunkier / finer pixels" | `grid` |
| "More hand-drawn shading" / "smoother shading" | `ramp` lower / higher |
| "Stronger outlines" / "no outlines" | `outline` |
| "Light the edges" | `rim` |
| "Cooler shadows, warmer lights" | `hue_shift` |
| "Fade the far layers" | `haze` |
| "Blur the far layers" | `far_blur` |
| "Floating specks of light" | `motes` |

## Pixel Art Pro (`--style pixel-pro`)

Presets: "the full look" `--preset showcase`, "night, lamps glowing" `--preset night`, "no blur, every pixel sharp" `--preset crisp`, "finer, closer to 3D" `--preset hd`. New in V2.22: "court in the sky" `--preset skycourt`, "night game" `--preset nightcourt`, "drowned library" `--preset drowned`.

| Say | Lever |
|---|---|
| "Chunkier / finer pixels" | `grid` |
| "Bigger / smaller texture pixels" | `texels` lower / higher |
| "Simpler textures" | `tex_steps` lower |
| "More like real pixel art" / "smoother" | `steps` lower / higher |
| "Light catches the texture more" | `bumps` |
| "Wet streets, more reflection" | `shine` |
| "Stronger outlines" | `outline` |
| "Light the edges" | `rim` |
| "Cooler shadows, warmer lights" | `hue_shift` |
| "Light beams" | `shafts` |
| "Miniature-set blur" / "everything sharp" | `tilt` |
| "Fade the far layers" | `haze` |
| "Floating specks of light" | `motes` |

## Claymation Basic (`--style clay-basic`)

The V1 look. Presets: `--preset clay`, and "painted, like NO WAY BACK" `--preset painted`.

| Say | Lever |
|---|---|
| "Deeper / no thumb marks" | `thumbs` |
| "More painted" | `painted` |
| "Darken the edges of the frame" | `edges` |
| "More grain" | `grain` |
| "Leave non-clay surfaces alone" | `turn_to_clay=off` |

## Claymation Enhanced (`--style clay-enhanced`)

Presets: "studio" `--preset studio`, "rough, kid-made" `--preset rough`, "smooth, careful" `--preset smooth`.

| Say | Lever |
|---|---|
| "Deeper fingerprints" | `prints` |
| "Bigger fingerprints, so the set feels tiny" | `print_size` |
| "More wonky" / "neater shapes" | `lumpy` |
| "Softer edges" | `round` |
| "Waxier" | `wax` |
| "Oilier, fresher clay" / "dry clay" | `shine` |
| "Softer shadows" | `soft_light` |
| "Miniature blur" | `focus` |
| "Keep metal as real metal" | `clay_metal=off` |

## Claymation Pro (`--style clay-pro`)

Takes every Enhanced lever, plus the ones below. Presets: "feature film" `--preset feature`, "night scene" `--preset midnight`, "sunny" `--preset daylight`, "everything in focus" `--preset deep_focus`. New in V2.22: "long winter night" `--preset longnight`.

| Say | Lever |
|---|---|
| "Oily sheen" | `grease` |
| "Light them from behind" | `rim` |
| "Blue / orange / pink / green back light" | `rim_hue` = cool, warm, pink, green |
| "More film look" | `film` |

## PhotoReal Pro (`--style photoreal-pro`)

Presets: "film still" `--preset cinema`, "golden hour" `--preset golden`, "grey day" `--preset overcast`, "brand new, no dirt" `--preset spotless`. New in V2.22, from the showcase pictures: "cold battlefield" `--preset frontline`, "hero portrait" `--preset portrait`, "blown-open wall" `--preset breach`, "bright toy kingdom" `--preset kingdom`, "golden racing day" `--preset speedway`, "sunlit tomb" `--preset tomb`, "stadium" `--preset arena`.

| Say | Lever |
|---|---|
| "Sharper textures" | `texture` |
| "Deeper bumps and dents" | `bumps` |
| "More detail up close" | `detail` |
| "Edges should catch the light" | `edges` |
| "More worn" / "like new" | `wear` |
| "Dirtier" / "cleaner" | `dirt` |
| "Make each part a bit different" | `variety` |
| "Wetter, glossier" | `shine` |
| "Razor-sharp / soft shadows" | `sun_soft` |
| "Blur the background like a real lens" | `lens` |
| "Hazier, more light beams" | `air` |
| "Don't auto-adjust the exposure" | `auto` |
| "Bring out the texture" | `clarity` |
| "Change the colour mood" | `grade` = film, neutral, golden, cold, green |
| "More like a real camera" / "perfect lens" | `lens_flaws` |

Scenes can also use real glass and rounded, light-catching edges (`ior`, `round` on a material).

## Abstract (`--style abstract`)

Presets: "surreal painting" `--preset surreal`, "quantum" `--preset quantum`, "spirit realm" `--preset spirit`, "fever dream" `--preset fever`.

| Say | Lever |
|---|---|
| "More versions of it at once" | `states` |
| "Spread the versions apart" | `apart` |
| "Melt it more" | `dissolve` |
| "I still want to recognise it" / "let it go" | `anchor` higher / lower |
| "Vast and slow" / "restless" | `currents` lower / higher |
| "Ripples in the empty space" | `waves` |
| "Threads of light" | `threads` |
| "Pieces breaking off" | `particles` |
| "Different colour journey" | `trip` = aurora, ember, deep, bloom, ghost, none |
| "Keep the original colours" | `recolor` lower |
| "Thicker paint" | `paint` |
| "More mist" | `veil` |

## Santa (`--style santa`)

Presets: "village on the mantel" `--preset village`, "buried in snow" `--preset snowed_in`, "shop window" `--preset shop_window`, "old family photo" `--preset old_photo`.

| Say | Lever |
|---|---|
| "More snow on the roofs" | `snow` |
| "Shinier porcelain" | `glaze` |
| "More hand-painted" | `hand_paint` |
| "Chunkier, more moulded" | `chunky` |
| "Cosier, warmer light" | `warm` |
| "Brighter windows" | `windows` |
| "More twinkle" | `sparkle` |
| "Let it snow" | `flakes` |
| "Turn the far lights into glowing discs" | `focus` |
| "More nostalgic" | `memory` |

Ask for: houses, a clock-tower town hall, bandstand, trees, lamp posts, carollers, skaters, snowmen, sleighs, toy train, carousel, garlands, mugs of cocoa.

## Anime Basic (`--style anime-basic`)

Presets: "anime film" `--preset film`, "TV episode" `--preset tv`, "sunset" `--preset sunset`, "night" `--preset night`.

| Say | Lever |
|---|---|
| "More / fewer shadow steps" | `tones` |
| "Darker shadows" | `shade` |
| "Purple / blue / rosy shadows" | `shade_hue` = violet, blue, rose, none |
| "Thicker / thinner lines" | `line` |
| "Black lines" / "coloured lines" | `line_color` |
| "More inner lines" | `detail` |
| "More painted background" | `backdrop` |
| "Shinier hair" | `shine` |
| "Bright edge on the sunny side" | `rim` |
| "Light beams" | `beams` |
| "Dreamier" | `glow` |
| "Floating petals of light" | `motes` |
| "Tint everything with the sky" | `sky_wash` |

## Anime Ultra, a preview (`--style anime-ultra`)

New in V2.22 and still a preview: the look works, but it is the first version. Presets: "anime film" `--preset film`, "evening light" `--preset dusk`, "sweet and pastel" `--preset sweet`. It has every Anime Basic lever, plus:

| Say | Lever |
|---|---|
| "Softer, rounder light on people" | `wrap` |
| "Warm glow on the skin" | `warm_edge` |
| "Dreamier, softer light over everything" | `dream` |
| "Blur the background" | `lens` |
| "More film grain" | `film` |
| "Softer, sweeter colours" | `pastel` |

Anything in a scene whose material name starts with `c_` is drawn as a character. A scene can add more with `cast=("p_", ...)`.

---

# KLOUDRAY V2 (also in V2.1, unchanged)

## Pick a style

| Say | You get |
|---|---|
| "Pixel art, 8-bit" | `--style pixel --preset 8bit`: 256 wide, fixed retro palette, 4 colours per tile |
| "Pixel art, 16-bit" | `--preset 16bit`: 320 wide, richer colour, dithering |
| "Modern pixel art" | `--preset hybrid`: 512 wide, soft glow |
| "Big chunky pixels" | `--preset chunky`: 160 wide |
| "Comic book" | `--style comic --preset color` |
| "Noir comic" | `--preset noir`: black and white, solid blacks, white scratch lines |
| "Comic at night, full of lanterns" (V2.22) | `--preset lanterns`: deep teal, heavy blacks, glowing lamps |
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

## Every V2 and V2.1 style also takes the V1 camera, light, air and material requests

They belong to the scene, so they work the same way. V2 and V2.1 add a straight-on camera: "make it a side-scroller view" or "make it isometric" (`ortho`).

## Filters

New in V2.22: the eleven filters from Kloudray Studio work here too. A filter sits on top of any style and you can stack them: `--filter sepia --filter film`.

| Say | Filter | What it does |
|---|---|---|
| "Big pixels" | `blocks` | Chunky squares. |
| "Arcade screen" | `crt` | Scan lines and glowing colour dots from an old tube TV. |
| "Comic dots" | `dots` | Printed dots in the shadows. |
| "Dream glow" | `dream` | Soft light spilling from everything bright. |
| "Film grain" | `film` | Fine grain and softer blacks, like a cinema print. |
| "Monochrome" | `mono` | Black and white with rich darks. |
| "Night" | `night` | Moonlight: blue, dark and quiet. |
| "Vivid" | `popout` | Stronger colour and contrast. |
| "Screen print" | `poster` | Only a few flat, bold colours. |
| "Sepia" | `sepia` | Old brown photograph. |
| "Sunset" | `sunset` | Late golden light. |

Every filter has one lever, `amount`, from 0 to 1, and two presets, `normal` and `light`. Example: `--filter crt/light` or `--filter sepia:amount=0.4`.

## Output

| Say | Setting |
|---|---|
| "Quick preview" | `--quality draft` (under a minute for most scenes) |
| "Good" / "final" | `--quality good`, `--quality best` |
| "Cleaner, less noise" | `--spp` higher |
| "Same thing, another roll" | `--seed` |

## Full request, as an example

> Kloudray V2.1, comic, noir. A lighthouse on a cliff in a storm, low camera looking up. Heavy blacks, keep only the gold, thicker ink, no border. Draft first.

## Not possible yet

Video in V2 or V2.1, real-time or in-game rendering, importing 3D models, transparent PNGs or sprite sheets, close-up realistic people. Say "add it" and it can be planned.
