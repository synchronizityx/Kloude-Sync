# The asset factory

Makes 2D game assets that belong together: characters, objects, pickups, effects, menus, letters, tiles and stages. Kloudray makes the art. Your game engine makes the game.

## How a character stays the same

Characters are puppets, not pictures. Everything that makes Milo Milo (bone lengths, colours, hair, clothes, the seed for his curls) is saved in `game-assets/<project>/characters/milo/character.json`. Moves only change joint angles.

- Anything you did not ask for is picked once, written down and never picked again.
- Before every new move the saved design is drawn again and compared with his `reference.png`. If he would look different, it stops and says so. Nothing is replaced.
- New gear is a new revision. Earlier art stays. Making something again saves `v2` next to `v1`.
- Back up the `game-assets` folder: it *is* the memory.

## Ask in plain English, or be exact

```bash
python3 factory.py "Make Milo climb" --quality draft
python3 factory.py --plan "A cave with crystals and a wizard named Oswin"   # only says what it would make
python3 factory.py words                                                     # everything it can make
python3 factory.py character Pip top=coat top_color=mustard hair=ponytail hair_color=ginger hat=beanie
python3 factory.py move Pip walk attack        python3 factory.py gear Pip sword        python3 factory.py gear Pip -sword
python3 factory.py object door chest           python3 factory.py item coin gem         python3 factory.py effect explosion
python3 factory.py menu panel button           python3 factory.py font                  python3 factory.py tiles forest
python3 factory.py scene forest 2 --size 1280x720
python3 factory.py check Milo                  python3 factory.py again object/door     python3 factory.py export
```

The English reader is a word list, not an AI. It tells you which words it did not know and never makes something else instead. Claude or Grok can turn freer requests into the exact commands.

## What it can make

| Kind | Choices |
|---|---|
| Moves | idle, walk, run, jump, fall, land, backflip, climb, crouch, attack, hurt, skate, celebrate |
| Bodies | people, robots, and fox, cat or bunny people. Height, head, width, legs, arms and boots can be changed |
| Clothes | jacket, coat, vest, hoodie, scarf, cape, gloves, belt, backpack, goggles, cap, beanie, explorer hat, wizard hat, helmet |
| Gear | sword, shield, wand, lantern, skateboard, balloon |
| Objects | door, chest, crate, barrel, switch, lamp, sign, table, stool, ladder, rock, bush, mushroom, flower, machine |
| Items | coin, gem, star, heart, key, potion, apple, scroll, book, sword, shield, wand, ring, crown, bomb, compass, lantern |
| Effects | smoke, explosion, sparks, splash, impact, energy, magic |
| Menus | panel, dialog, button (3 states), slot (2), bars, cursor, 7 icons, and a bitmap font |
| Stages | forest, cave, desert, snow, three each, in five layers, at any of seven times of day |

## Quality and time

Measured on two CPU cores, no graphics card.

| | Characters | Stage | Use for |
|---|---|---|---|
| `draft` | 64 px per metre, under 1 s a frame | 640 x 360, about 15 s | Checking ideas |
| `standard` | 128 px per metre, about 1 s a frame | 1920 x 1080, 1 to 2 min | The game |
| `high` | 256 px per metre, about 5 s a frame | 2560 x 1440, several minutes (not timed) | Posters, close-ups |

Keep one game on one quality, so everything stays in scale.

## In Godot 4

`export` writes one folder and one ZIP with PNG, JSON, a README and `kloudray_pack.gd`, a small helper that builds the animated character, the Parallax2D layers and the font. Tested in Godot 4.4.1 with `tools/check_godot.py`. Stages use Parallax2D, which needs Godot 4.3 or newer.

## Known limits

- **No four-legged animals, monsters or other body shapes yet.** Enemies can be people, robots or animal people.
- **Moves, gear and objects are a fixed list.** A new one is a small piece of code, not a sentence.
- Characters face right (climbing is seen from behind). Flip them in the engine for left. No front or top-down walks.
- Jumps are drawn in place and the game moves the character. The backflip's hop is drawn in.
- The font is a picture font with small capitals and basic punctuation, no accents. It is not a TTF.
- Scroll speeds are suggestions.
- Gear is drawn into the frames. It is not a separate layer.
- Tested on Linux. It has not been tried on Windows or Mac yet.
- Drawing the same character on a different kind of computer may differ by tiny rounding. The check allows for that.

## For after V3 planning starts

Other body shapes for enemies, more moves, gear as a separate layer, more places, accents in the font.

## Rules this keeps

No reference pictures, no copied sprites, no outside image service, no downloaded assets. Every shape is built from code in this folder.
