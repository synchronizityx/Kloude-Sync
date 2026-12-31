# Scene settings

Every value lives in the scene script; this is the short version. Units are metres. Cameras are `position -> target, vertical field of view`. Colours are linear RGB. Note that +x points to image **left**.

| Scene | Camera | Samples | Random seed |
|---|---|---|---|
| 01 Impossible Journey | (-0.55, -0.35, -5.2) -> (0.05, 0.75, 6), 50 deg, set in `kloudray/src/volume.cpp` | raymarched | none |
| 02 Captain's Secret | (0.75, 1.38, -4.35) -> (0.12, 1.45, 4), 47 deg | 56 | 4 |
| 03 Life Aboard | (-0.42, 1.36, -0.95) -> (0.12, 1.02, 4.2), 52 deg, slight depth of field | 64 | 11 |
| 04 Unknown Planet | (2.6, 13.1, -6.8) -> (-4, 26.5, 100), 44 deg | 36 | 5 |
| 05 Navigation Beacon | about 1 m above ground at (-0.55, -2.2) -> (0.15, 2.95, 6), 49 deg, slight tilt | 36 | 8 (dust: 3) |

Scenes 06 to 10 and `s2_01` to `s2_10` keep everything in one place: the `shoot(...)` call on the last line of each script holds the camera, light, fog, exposure and grade, and `default_rng(...)` near the top is the seed.

## Palette and light

- **01:** ember orange and rose in the gap, cold teal and near-black in the cliffs. Ship and trail are drawn in the scene script.
- **02:** jade, violet and pale gold outside, near-black room. A small warm lamp behind an open door throws one crew member's shadow across the floor toward the captain.
- **03:** tungsten table lamp, white work light, cool teal from the far hatch.
- **04:** coral and magenta rock, green-gold sky, low sun straight ahead between the towers. Fog thins with height. Tower positions, widths and heights are the list `T`; the porous texture comes from the gyroid `g`.
- **05:** slate blue storm with one vermilion beacon. The bright eye of the storm is also the direction of the soft main light.

- **06:** warm lanterns and coloured goods against a dusky blue shaft.
- **07:** hard amber side light on brown rock, slate-blue gaps.
- **08:** bone-white display light, dark figures, thin red lines.
- **09:** violet dusk with strands of gold, rose, teal and white.
- **10:** one orange heater in a grey-green room.
- **s2_01:** saturated greens and violets, overhead sun. **s2_02:** pastel coral, turquoise and yellow. **s2_03:** pink dawn, pale blue ice, dark red plants. **s2_04:** orange, crimson and cream bands.
- **s2_05:** honey-coloured clay with mixed bright cloth. **s2_06:** gold grass, teal hosts, soft morning sky. **s2_07:** warm hold against a white blizzard. **s2_08:** grey-green ward with glowing jars.
- **s2_09:** magenta to blue, turquoise crystals, one bright trail. **s2_10:** blue-grey against pale backlight.

## Easy things to change

- Mood: `sunc`, `fog`, material `e=` (glow), and the number after `bloom(...)` in the grade line (exposure).
- Look: the last argument of `paint(...)` runs from 0 (clean render) to 1 (fully painterly).
- Staging: `human(...)` position, yaw, hand and foot targets.
